"""Pinned MPLPB profile/provenance checks plus explicit BOA action permissions.

Profile classification is a serving filter, NOT an access-control mechanism.
Permission is checked before even metadata access. Host code supplies the actor
and observer identities; names in an archive body cannot grant capabilities.
"""
from dataclasses import asdict, dataclass
import json
import re

from mplpb_swarm.page import Page, ORIGINS
from mplpb_swarm.profiles import Profile
from mplpb_swarm.origin import check_teachable, RatificationRequired

from .archives import Archive, Conflict, Header, sha256
from .upstream import source_identity

MAX_BYTES = 1024 * 1024


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


@dataclass(frozen=True)
class Rule:
    principal: str
    archive: str
    key: str
    operation: str
    effect: str


class Policy:
    def __init__(self, rules):
        self.rules = tuple(Rule(**r) for r in rules)
        for r in self.rules:
            if r.operation not in ('read', 'write') or r.effect not in ('allow', 'deny'):
                raise ValueError('Unknown policy operation/effect')
            if any(not isinstance(v, str) or not v for v in asdict(r).values()):
                raise ValueError('Policy fields require nonempty strings')
        self.digest = sha256(canonical([asdict(r) for r in self.rules]))

    def permits(self, principal, archive, key, operation):
        matches = [r.effect for r in self.rules if
                   (r.principal, r.archive, r.key, r.operation) == (principal, archive, key, operation)]
        return 'allow' in matches and 'deny' not in matches


class Refused(RuntimeError):
    pass


class Controller:
    """A host-bound actor, not a caller-chosen role in each request.

    Trusted configuration, adapters, journal and this process must be protected
    by the deployment. This Python object is not an OS sandbox or an identity
    provider. A new current policy/session is required after revocation.
    """
    def __init__(self, archives: dict[str, Archive], journal, policy: Policy,
                 actor: str, observer: str, run_id: str, profile: Profile):
        self.archives, self.journal, self.policy = dict(archives), journal, policy
        self.actor, self.observer, self.run_id, self.profile = actor, observer, run_id, profile
        self._sources = {}
        self.contract = {'policy_sha256': policy.digest, 'profile': asdict(profile),
                         'implementation': source_identity(),
                         'actor': actor, 'observer': observer, 'run_id': run_id}
        self.contract_sha256 = sha256(canonical(self.contract))

    def _permit(self, principal, archive, key, operation):
        if not self.policy.permits(principal, archive, key, operation):
            raise Refused(operation + '_not_permitted:' + principal)

    def _page(self, key, value: Header):
        if (value.status != 'current' or value.origin not in ORIGINS or
                type(value.depth) is not int or value.depth < 0 or
                not isinstance(value.classification, str) or type(value.revision) is not int or
                value.revision < 1 or type(value.size) is not int or not 0 <= value.size <= MAX_BYTES or
                not re.fullmatch('[0-9a-f]{64}', value.digest)):
            raise Refused('invalid_or_noncurrent_source_metadata')
        if (value.origin == 'human' and value.depth != 0) or (value.origin != 'human' and value.depth == 0):
            raise Refused('inconsistent_origin_depth')
        page = Page(key, key, status=value.status, origin=value.origin,
                    origin_depth=value.depth, classification=value.classification)
        reasons = self.profile.refusals_for(page)
        if reasons:
            raise Refused('mplpb_profile_refusal:' + '; '.join(reasons))
        return page

    def _read(self, archive, key, expected):
        backend = self.archives[archive]
        value = backend.head(key)
        if value is None:
            raise Refused('source_absent')
        page = self._page(key, value)  # eligibility before body access
        if expected != 'observe' and value.revision != expected:
            raise Conflict('read precondition changed')
        body = backend.read(key, value.revision)
        if type(body) is not bytes or len(body) != value.size or sha256(body) != value.digest:
            raise Refused('source_body_pin_mismatch')
        return value, body, page

    def run(self, request):
        """Read/write one explicit object. Returns (body or None, receipt).

        A duplicate returns the retained receipt without rereading/reapplying.
        Plain bodies, arbitrary code, shell commands and role changes are not
        accepted as instructions. Only the structured action is dispatched.
        """
        allowed = {'id', 'archive', 'key', 'operation', 'expected_revision', 'data', 'sources'}
        if not isinstance(request, dict) or set(request) - allowed:
            raise ValueError('Unknown request fields')
        operation_id = request.get('id', '')
        archive, key, operation = (request.get(n) for n in ('archive', 'key', 'operation'))
        if (not re.fullmatch('[A-Za-z0-9_.:-]{1,100}', operation_id) or
                not isinstance(archive, str) or not isinstance(key, str) or
                not key or len(key.encode()) > 512 or operation not in ('read', 'write')):
            raise ValueError('Invalid action identity/locator/operation')
        expected = request.get('expected_revision', 'observe' if operation == 'read' else 'missing')
        if expected not in (None, 'observe') and (type(expected) is not int or expected < 1):
            raise ValueError('Invalid expected revision')
        if operation == 'write' and expected == 'observe':
            raise ValueError('Write needs a specific version or explicit null for absence')
        data = request.get('data')
        if operation == 'write' and (type(data) is not bytes or len(data) > MAX_BYTES):
            raise ValueError('Write requires at most 1 MiB of bytes')
        if operation == 'read' and ('data' in request or 'sources' in request):
            raise ValueError('Read cannot carry write arguments')
        source_ids = request.get('sources', [])
        if not isinstance(source_ids, list) or len(source_ids) > 64 or any(not isinstance(x, str) for x in source_ids):
            raise ValueError('At most 64 prior source-read IDs are allowed')
        summary = {k: v for k, v in request.items() if k != 'data'}
        summary.update(contract_sha256=self.contract_sha256, expected_revision=expected)
        if data is not None:
            summary.update(data_sha256=sha256(data), data_bytes=len(data))
        fingerprint = sha256(canonical(summary))
        prior = self.journal.reserve(operation_id, fingerprint, summary)
        if prior is not None:
            return None, prior
        result = {'id': operation_id, 'contract_sha256': self.contract_sha256,
                  'policy_sha256': self.policy.digest, 'operation': operation,
                  'archive': archive, 'key': key}
        body = None
        attempted_write = False
        adapter_returned = False
        try:
            if self.journal.has_uncertain(self.contract_sha256, operation_id):
                raise Refused('contract_halted_on_uncertain_prior_effect')
            self._permit(self.actor, archive, key, operation)
            if archive not in self.archives:
                raise Refused('unregistered_archive')
            if operation == 'read':
                value, body, page = self._read(archive, key, expected)
                self._sources[operation_id] = (archive, key, value, page)
                result.update(status='read', observed=asdict(value))
            else:
                # Readback is separately authorized. Failure here has no effect.
                self._permit(self.observer, archive, key, 'read')
                pages = []
                for source_id in source_ids:
                    if source_id not in self._sources:
                        raise Refused('source_not_read_in_this_session')
                    source_archive, source_key, source_value, page = self._sources[source_id]
                    self._permit(self.actor, source_archive, source_key, 'read')
                    if self.archives[source_archive].head(source_key) != source_value:
                        raise Conflict('source changed after read')
                    pages.append(page)
                ok, reason = self.profile.may_teach_from(pages)
                if not ok:
                    raise Refused('mplpb_write_refusal:' + reason)
                depth = check_teachable(pages, threshold=self.profile.depth_threshold)
                metadata = {'origin': 'taught', 'depth': depth, 'status': 'current',
                            'classification': 'internal'}
                # Avoid writing an output the same frozen profile cannot observe.
                self._page(key, Header(1, sha256(data), len(data), 'taught', depth, 'current', 'internal'))
                attempted_write = True
                new = self.archives[archive].compare_and_swap(key, expected, data, metadata)
                adapter_returned = True
                value, observed, _ = self._read(archive, key, new.revision)
                if sha256(observed) != sha256(data) or value != new:
                    raise Refused('write_readback_mismatch')
                result.update(status='written', observed=asdict(value),
                              observation='separate_adapter_readback_same_trusted_host')
        except Conflict:
            result.update(status='indeterminate' if adapter_returned else 'conflict',
                          reason='readback_raced_after_write' if adapter_returned else 'revision_precondition_changed')
        except (Refused, RatificationRequired) as error:
            result.update(status='indeterminate' if attempted_write else 'denied', reason=str(error))
        except Exception as error:
            # A write can have happened before an adapter/observer raises.
            result.update(status='indeterminate' if attempted_write else 'failed', reason=type(error).__name__)
        self.journal.finish(operation_id, result)  # failure leaves reservation; no redispatch
        return body if result['status'] == 'read' else None, result
