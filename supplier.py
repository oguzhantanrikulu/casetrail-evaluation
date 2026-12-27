"""Offline supplier-number heuristic adapted from the December replay."""
import re

# Bounded gaps allow embedded spaces in 'company' from text extraction.
# No gap may cross a page break. Do not strip whitespace from the evidence.
COMPANY = r"[ \t]{0,2}".join("company")
LABEL = rf"""
(?<!\w)
(?:
    (?:registered\s+)?{COMPANY}\s+(?:reg(?:istration)?\.?\s+)? |
    (?:registered|registration)\s+ |
    registered\s+in\s+(?:england(?:\s+(?:and|&)\s+wales)?|scotland|wales|northern\s+ireland)\s+(?:under\s+)?
)
(?:number|no\.?|\#)(?![a-z])
(?:\s*\((?:england(?:\s+(?:and|&)\s+wales)?|scotland|wales|northern\s+ireland)\))?
[\s:,.\#=–—-]{{0,12}}
(?P<number>(?:[0-9]{{8}}|[a-z]{{2}}[0-9]{{6}}))(?!\w|[-/.][0-9])
"""
ROLE = re.compile(LABEL, re.I | re.X | re.ASCII)
RETRACT = re.compile(r"^\s*[(,;:\-]?\s*(?:is\s+|was\s+)?(?:invalid|withdrawn|obsolete|superseded|incorrect|wrong|cancelled|replaced|in error)\b", re.I)

# A scope change can govern a whole block, e.g. a draft heading above a quote.
# For short excerpts prefer missing a suggestion to using retracted evidence.
STALE = re.compile(
    r"\b(?:draft|superseded|obsolete|withdrawn|cancelled|corrected|correction|"
    r"disregard|incorrect|replaced|invalid|void|typo|no longer valid)\b", re.I)

OWN = re.compile(r"\b(?:supplier|vendor|seller|contractor|contracting supplier|billed by|supplied by|invoice from|shipper|provider)\b", re.I)
OTHER = re.compile(r"\b(?:buyer|purchaser|customer|client|guarantor|agent|recipient|parent|subsidiary|dealer|lender|broker|auditor|banker|bank|insurer|beneficiary|issuer|buyer.s agent|ship to|bill to|sold to|billed to|ordered by|payee)\b", re.I)
OLD = re.compile(r"\b(?:old|former|historical?|previous|replaced|invalid|dated copy|expired|not)\b", re.I)
ORDER = re.compile(r"\b(?:purchase\s+order|p\.?o\.?\s+(?:no|number)|invoice)\b", re.I)


def scoped(text):
    """Return the single surviving number, or abstain on ambiguity."""
    if STALE.search(text):
        return None
    multiple_roles = ORDER.search(text) or OTHER.search(text)
    numbers = set()
    for page in text.split("\f"):
        for match in ROLE.finditer(page):
            # Keep the original look-back window and local paragraph boundary.
            context = page[max(0, match.start() - 155):match.start()]
            context = re.split(r"\n\s*\n|\|\|", context)[-1]
            roles = [(m.start(), 1) for m in OWN.finditer(context)]
            roles.extend((m.start(), -1) for m in OTHER.finditer(context))
            nearest = max(roles)[1] if roles else 0
            if nearest < 0 or (not nearest and multiple_roles):
                continue
            if OLD.search(re.split(r"[.;|\n]", context)[-1]):
                continue
            if RETRACT.match(page[match.end():match.end() + 58]):
                continue
            numbers.add(match["number"])
    return next(iter(numbers)) if len(numbers) == 1 else None
