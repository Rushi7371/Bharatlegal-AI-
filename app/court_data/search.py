"""Parameterized PostgreSQL search statements and bounded search inputs."""
CASE_SEARCH_SQL = """
SELECT canonical_id, jurisdiction, court_name, case_number, case_year, cnr,
       case_type, status, source_id, source_url, retrieved_at
FROM court_cases
WHERE (%(cnr)s IS NOT NULL AND cnr = %(cnr)s)
   OR (%(case_number_normalised)s IS NOT NULL
       AND case_number_normalised LIKE %(case_number_normalised)s)
ORDER BY updated_at DESC
LIMIT %(limit)s
"""
DOCUMENT_SEARCH_SQL = """
SELECT canonical_id, document_type, title, document_url, source_id, source_url, retrieved_at
FROM court_documents
WHERE search_vector @@ websearch_to_tsquery('simple', %(query)s)
ORDER BY ts_rank(search_vector, websearch_to_tsquery('simple', %(query)s)) DESC
LIMIT %(limit)s
"""


def validate_limit(limit, maximum=100):
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    if isinstance(maximum, bool) or not isinstance(maximum, int) or maximum < 1:
        raise ValueError("maximum must be a positive integer")
    return min(limit, maximum)
