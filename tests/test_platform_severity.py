from detection.severity_classifier import classify_platform_incident_severity


def test_critical_platform_event_gets_high_initial_severity():
    result = classify_platform_incident_severity(
        "Critical production outage and data loss"
    )
    assert result["severity"] == "High"


def test_platform_failure_gets_medium_initial_severity():
    result = classify_platform_incident_severity(
        "Pipeline failed and API returned HTTP 503"
    )
    assert result["severity"] == "Medium"


def test_unknown_platform_event_is_not_assigned_fake_severity():
    result = classify_platform_incident_severity(
        "A new event type appeared"
    )
    assert result["severity"] == "Unclassified"



def test_http_429_rate_limit_gets_medium_initial_severity():
    result = classify_platform_incident_severity(
        "Production ingestion is receiving HTTP 429 too many requests."
    )
    assert result["severity"] == "Medium"
    assert "http 429" in result["severity_reason"]


def test_rate_limit_phrase_gets_medium_initial_severity():
    result = classify_platform_incident_severity(
        "The external API rate limit is blocking ingestion."
    )
    assert result["severity"] == "Medium"



def test_resource_exhaustion_gets_medium_initial_severity():
    result = classify_platform_incident_severity(
        "The production data processing service is experiencing resource exhaustion."
    )
    assert result["severity"] == "Medium"
    assert "resource exhaustion" in result["severity_reason"]
