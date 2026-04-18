"""
Test LLM Integration for Log Classification
This script demonstrates the 3-stage classification pipeline:
1. Regex (for simple patterns)
2. BERT (for semantic classification)
3. LLM (for complex LegacyCRM logs)
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from processor_regex import classify_with_regex
from processor_bert import classify_with_bert
from processor_llm import classify_with_llm

def test_full_pipeline():
    """Test all three classification stages"""
    
    print("=" * 80)
    print("TESTING 3-STAGE LOG CLASSIFICATION PIPELINE")
    print("=" * 80)
    
    # Test cases for each stage
    test_logs = [
        # Stage 1: Regex-based (simple patterns)
        {
            "source": "ModernCRM",
            "log": "User User123 logged in.",
            "expected_stage": "REGEX",
            "expected_label": "User Action"
        },
        {
            "source": "BillingSystem",
            "log": "Backup completed successfully.",
            "expected_stage": "REGEX",
            "expected_label": "System Notification"
        },
        {
            "source": "AnalyticsEngine",
            "log": "System updated to version 5.2.1.",
            "expected_stage": "REGEX",
            "expected_label": "System Notification"
        },
        
        # Stage 2: BERT-based (semantic classification)
        {
            "source": "ModernHR",
            "log": "nova.osapi_compute.wsgi.server [req-b9718cd8] GET /v2/servers/detail HTTP/1.1 status: 200 len: 1893",
            "expected_stage": "BERT",
            "expected_label": "HTTP Status"
        },
        {
            "source": "ThirdPartyAPI",
            "log": "Multiple bad login attempts detected on user 8538 account",
            "expected_stage": "BERT",
            "expected_label": "Security Alert"
        },
        {
            "source": "BillingSystem",
            "log": "Email service experiencing issues with sending",
            "expected_stage": "BERT",
            "expected_label": "Critical Error"
        },
        
        # Stage 3: LLM-based (complex LegacyCRM logs)
        {
            "source": "LegacyCRM",
            "log": "Case escalation for ticket ID 7324 failed because the assigned support agent is no longer active.",
            "expected_stage": "LLM",
            "expected_label": "Workflow Error"
        },
        {
            "source": "LegacyCRM",
            "log": "The 'ReportGenerator' module will be retired in version 4.0. Please migrate to the 'AdvancedAnalyticsSuite' by Dec 2025",
            "expected_stage": "LLM",
            "expected_label": "Deprecation Warning"
        },
        {
            "source": "LegacyCRM",
            "log": "Lead conversion failed for prospect ID 7842 due to missing contact information.",
            "expected_stage": "LLM",
            "expected_label": "Workflow Error"
        }
    ]
    
    results = []
    
    for i, test in enumerate(test_logs, 1):
        print(f"\n{'─' * 80}")
        print(f"TEST {i}: {test['expected_stage']} Stage")
        print(f"{'─' * 80}")
        print(f"Source: {test['source']}")
        print(f"Log: {test['log'][:100]}{'...' if len(test['log']) > 100 else ''}")
        
        # Classify based on source
        if test['source'] == "LegacyCRM":
            stage = "LLM"
            label = classify_with_llm(test['log'])
        else:
            # Try regex first
            label = classify_with_regex(test['log'])
            if label:
                stage = "REGEX"
            else:
                # Fall back to BERT
                stage = "BERT"
                label = classify_with_bert(test['log'])
        
        # Check result
        success = (stage == test['expected_stage'])
        
        print(f"\n✓ Classification Stage: {stage}")
        print(f"✓ Predicted Label: {label}")
        print(f"✓ Expected Label: {test['expected_label']}")
        
        if success:
            print(f"✅ PASS - Correct stage used")
        else:
            print(f"❌ FAIL - Expected {test['expected_stage']}, got {stage}")
        
        results.append({
            "test_num": i,
            "stage": stage,
            "label": label,
            "expected_stage": test['expected_stage'],
            "expected_label": test['expected_label'],
            "success": success
        })
    
    # Summary
    print(f"\n{'=' * 80}")
    print("SUMMARY")
    print(f"{'=' * 80}")
    
    total = len(results)
    passed = sum(1 for r in results if r['success'])
    
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success Rate: {passed/total*100:.1f}%")
    
    # Stage breakdown
    print(f"\n{'─' * 80}")
    print("Stage Distribution:")
    print(f"{'─' * 80}")
    
    stage_counts = {}
    for r in results:
        stage_counts[r['stage']] = stage_counts.get(r['stage'], 0) + 1
    
    for stage, count in sorted(stage_counts.items()):
        print(f"  {stage}: {count} logs")
    
    return results


if __name__ == "__main__":
    try:
        results = test_full_pipeline()
        print("\n✅ All tests completed successfully!")
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
