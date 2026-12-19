"""Founder-authorized policy. Adapters must enforce scope before side effects.
No approval bypass is implemented; restricted operations remain blocked.
"""
from dataclasses import dataclass

ALLOWED = frozenset({
    "research_business_opportunities", "find_qualified_sales_prospects",
    "prepare_outreach_emails", "fix_code_development_branch",
    "open_github_pull_request", "run_automated_tests",
    "prepare_social_media_content", "monitor_infrastructure",
})
REPOS = frozenset({"venturestudio","smartprobonoip","MeetopiaAPP","ChessUniverseV2","theRounders","show-your-hand"})
GIT_ACTIONS = frozenset({"fix_code_development_branch","open_github_pull_request","run_automated_tests"})
@dataclass(frozen=True)
class Request:
    action: str
    repo: str = ""
    branch: str = ""
    spending: bool = False
    external_communication: bool = False
    production_change: bool = False
    destructive: bool = False

def decision(request):
    if type(request) is not Request:
        return False, "invalid request"
    if any(type(getattr(request,k)) is not bool for k in ("spending","external_communication","production_change","destructive")):
        return False, "invalid risk flags"
    if request.spending or request.external_communication or request.production_change or request.destructive:
        return False, "founder approval required"
    if request.action not in ALLOWED:
        return False, "action not authorized"
    if request.action in GIT_ACTIONS:
        if request.repo not in REPOS:
            return False, "repository not authorized"
        if not request.branch.startswith("agent/") or len(request.branch)<=6:
            return False, "isolated agent branch required"
    return True, "authorized within adapter scope"

def require(request):
    allowed, reason = decision(request)
    if not allowed:
        raise PermissionError(reason)
    return reason
