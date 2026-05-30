from app.ingest.patterns import ERROR_PATTERNS


def ingest_patterns():
    """Generate error pattern documents for ingestion."""
    docs = []
    for pattern in ERROR_PATTERNS:
        doc = f"""Error Type: {pattern['error_type']}
Category: {pattern['category']}
Severity: {pattern['severity']}
Symptoms: {', '.join(pattern['symptoms'])}

Description: {pattern['description']}

Root Cause: {pattern.get('root_cause', 'Unknown')}

Diagnosis: {pattern.get('diagnosis', '')}

Remediation: {pattern.get('remediation', '')}

Resource Kind: {pattern.get('resource_kind', 'Pod')}
K8s Version: {pattern.get('k8s_version', '1.28+')}"""
        docs.append(doc)
    return docs
