
import re


ROOT_CAUSE_RULES = [
    {
        "name": "Database Connectivity Failure",
        "patterns": [
            r"database connection failed",
            r"could not connect to database",
            r"postgres.*connection",
            r"psycopg.*error",
            r"connection refused.*database",
        ],
        "explanation": (
            "The application appears to be experiencing "
            "database connectivity problems."
        ),
        "confidence": 0.90,
    },
    {
        "name": "Memory Exhaustion",
        "patterns": [
            r"out of memory",
            r"memory exhausted",
            r"oomkilled",
            r"oom killer",
            r"cannot allocate memory",
        ],
        "explanation": (
            "The system appears to have insufficient available "
            "memory for its workload."
        ),
        "confidence": 0.95,
    },
    {
        "name": "Disk Capacity Exhaustion",
        "patterns": [
            r"no space left on device",
            r"disk full",
            r"disk space exhausted",
            r"filesystem.*full",
        ],
        "explanation": (
            "The system appears to have run out of available "
            "disk space."
        ),
        "confidence": 0.95,
    },
    {
        "name": "Network or Service Timeout",
        "patterns": [
            r"connection timed out",
            r"request timeout",
            r"operation timed out",
            r"read timed out",
        ],
        "explanation": (
            "A network request or service operation appears "
            "to be exceeding its allowed response time."
        ),
        "confidence": 0.85,
    },
    {
        "name": "Service Connectivity Failure",
        "patterns": [
            r"connection refused",
            r"connection reset",
            r"service unavailable",
            r"failed to connect",
        ],
        "explanation": (
            "The application appears unable to communicate "
            "with a required service."
        ),
        "confidence": 0.85,
    },
    {
        "name": "Resource Overload or Rate Limiting",
        "patterns": [
            r"too many requests",
            r"rate limit exceeded",
            r"request limit exceeded",
            r"resource exhausted",
        ],
        "explanation": (
            "The service may be experiencing excessive request "
            "load or resource limits."
        ),
        "confidence": 0.85,
    },
    {
        "name": "Application Error",
        "patterns": [
            r"exception",
            r"application error",
            r"internal server error",
            r"traceback",
            r"failed to execute",
        ],
        "explanation": (
            "An application-level error was detected. "
            "More evidence is required to identify its exact cause."
        ),
        "confidence": 0.60,
    },
]


def analyze_root_cause(log_messages):
    """
    Analyse log messages and identify a possible root cause.

    Returns:
        A dictionary containing the root cause,
        explanation, confidence and supporting evidence.
    """

    if not log_messages:
        return {
            "root_cause": "Undetermined",
            "explanation": "No log evidence was available.",
            "confidence": 0.0,
            "evidence": [],
        }

    matched_rules = {}

    for message in log_messages:

        if not message:
            continue

        text = str(message).lower()

        for rule in ROOT_CAUSE_RULES:

            for pattern in rule["patterns"]:

                if re.search(pattern, text, re.IGNORECASE):

                    rule_name = rule["name"]

                    if rule_name not in matched_rules:
                        matched_rules[rule_name] = {
                            "rule": rule,
                            "evidence": [],
                        }

                    matched_rules[rule_name]["evidence"].append(
                        str(message)
                    )

                    break

    if not matched_rules:
        return {
            "root_cause": "Undetermined",
            "explanation": (
                "No known root cause pattern matched the "
                "available log messages."
            ),
            "confidence": 0.0,
            "evidence": [],
        }

    best_match = max(
        matched_rules.values(),
        key=lambda item: (
            len(item["evidence"]),
            item["rule"]["confidence"],
        ),
    )

    rule = best_match["rule"]

    return {
        "root_cause": rule["name"],
        "explanation": rule["explanation"],
        "confidence": rule["confidence"],
        "evidence": best_match["evidence"],
    }
