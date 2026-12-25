
from app.services.incident_management.root_cause_analysis import (
    analyze_root_cause,
)


def run_tests():

    test_cases = [
        (
            "Database Connectivity Failure",
            ["Database connection failed"],
        ),
        (
            "Memory Exhaustion",
            ["Out of memory"],
        ),
        (
            "Disk Capacity Exhaustion",
            ["No space left on device"],
        ),
        (
            "Network or Service Timeout",
            ["Connection timed out"],
        ),
        (
            "Service Connectivity Failure",
            ["Connection refused"],
        ),
        (
            "Resource Overload or Rate Limiting",
            ["Too many requests"],
        ),
        (
            "Application Error",
            ["Application traceback occurred"],
        ),
        (
            "Undetermined",
            ["Everything is working normally"],
        ),
    ]

    passed = 0

    for expected_cause, messages in test_cases:

        result = analyze_root_cause(messages)

        actual_cause = result["root_cause"]

        print("\nExpected:", expected_cause)
        print("Actual:", actual_cause)

        assert actual_cause == expected_cause, (
            f"Test failed: Expected {expected_cause}, "
            f"but received {actual_cause}"
        )

        passed += 1
        print("Result: PASSED")

    print("\n----------------------------")
    print(f"Total tests passed: {passed}/{len(test_cases)}")
    print("All RCA tests passed!")
    print("----------------------------")


if __name__ == "__main__":
    run_tests()
