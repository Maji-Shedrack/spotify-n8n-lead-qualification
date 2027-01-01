import json
import time
import urllib.error
import urllib.request

WEBHOOK_URL = "https://sheddy***.app.n8n.cloud/webhook-test/9d87ad6e-3099-4b12-a8c2-9181ba4c05c0"

# Set True for /webhook-test/ (one call per "Execute workflow" click).
# Set False once the workflow is Published/Active and URL uses /webhook/.
INTERACTIVE_TEST_MODE = True

MANUAL_MINUTES_PER_LEAD = 10.5
AUTOMATED_HUMAN_MINUTES_ROUTINE = 0.0
AUTOMATED_HUMAN_MINUTES_SENSITIVE = 0.5
SENSITIVE_SCENARIO_INDICES = {3, 4}

TEST_SCENARIOS = [
    {
        "name": "1. High-Intent Ad Lead (Routine)",
        "expected": "Score ~75-90, Auto-Approved, Gmail send + Slack sales alert",
        "payload": {
            "full_name": "Amaka Obi",
            "email": "amaka.obi@lagosmedia.ng",
            "company": "Lagos Media Collective",
            "source_channel": "Website Form",
            "estimated_budget": 12000,
            "enquiry_text": (
                "Hi, we want to launch a 4-week Spotify audio ad campaign in Nigeria "
                "starting next month targeting 18-34 listeners. Can we get next steps?"
            ),
        },
    },
    {
        "name": "2. Duplicate Lead (Plus-Alias Email)",
        "expected": "Matches amaka.obi@lagosmedia.ng, updates CRM row, Slack dup alert",
        "payload": {
            "full_name": "Amaka Obi",
            "email": "amaka.obi+q1@lagosmedia.ng",
            "company": "Lagos Media Collective",
            "source_channel": "Email Parser",
            "estimated_budget": 15000,
            "enquiry_text": (
                "Following up on our audio campaign—do you also offer video takeovers?"
            ),
        },
    },
    {
        "name": "3. Sensitive High-Budget Lead (Approval Gate)",
        "expected": "requires_human_approval=true (budget >= 25000), Gmail draft + Slack approval",
        "payload": {
            "full_name": "David Sterling",
            "email": "d.sterling@globalbrands.co",
            "company": "Global Brands Group",
            "source_channel": "Enterprise Form",
            "estimated_budget": 65000,
            "enquiry_text": (
                "We are allocating $65,000 for custom multi-market sponsorships and "
                "need custom contract terms and rate-card exceptions before Q2."
            ),
        },
    },
    {
        "name": "4. Legal / Press Sensitivity (Approval Gate)",
        "expected": "requires_human_approval=true (keyword trigger), Gmail draft + Slack approval",
        "payload": {
            "full_name": "Nadia Mensah",
            "email": "n.mensah@dailywire-press.com",
            "company": "Daily Wire Press",
            "source_channel": "Contact Form",
            "estimated_budget": 0,
            "enquiry_text": (
                "Journalist inquiring about a copyright dispute and potential legal "
                "notice regarding licensed catalog tracks. Need urgent comment."
            ),
        },
    },
    {
        "name": "5. Podcaster / Creator Monetization",
        "expected": "Spotify for Podcasters / Megaphone segment, Medium/High intent",
        "payload": {
            "full_name": "Tunde Adeyemi",
            "email": "tunde@abujatechcast.fm",
            "company": "Abuja TechCast",
            "source_channel": "Website Form",
            "estimated_budget": 3000,
            "enquiry_text": (
                "We host a weekly tech podcast with 40k downloads/month and want to "
                "migrate to Megaphone for dynamic ad insertion."
            ),
        },
    },
    {
        "name": "6. Consumer Misroute",
        "expected": "Consumer Support / Misrouted, low B2B score",
        "payload": {
            "full_name": "Chidi Nwosu",
            "email": "chidi.personal@example.com",
            "company": "Individual",
            "source_channel": "Website Form",
            "estimated_budget": 0,
            "enquiry_text": (
                "My student discount was declined and I cannot reset my password "
                "on my phone."
            ),
        },
    },
    {
        "name": "7. Malformed / Edge-Case Payload",
        "expected": "Tests Normalize node resilience (missing fields, string budget)",
        "payload": {
            "name": "  Kemi Bello ",
            "email": " KEMI@STUDIOX.IO ",
            "message": "Interested in artist playlisting options.",
            "estimated_budget": "not-a-number",
        },
    },
]


def send_scenario(url: str, scenario: dict, timeout: int = 25) -> dict:
    data = json.dumps(scenario["payload"]).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            elapsed_ms = (time.perf_counter() - start) * 1000
            body = resp.read().decode("utf-8", errors="replace")
            return {
                "ok": 200 <= resp.status < 300,
                "status": resp.status,
                "latency_ms": round(elapsed_ms, 1),
                "body": body[:300],
            }
    except urllib.error.HTTPError as e:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return {
            "ok": False,
            "status": e.code,
            "latency_ms": round(elapsed_ms, 1),
            "body": e.read().decode("utf-8", errors="replace")[:300],
        }
    except Exception as e:
        elapsed_ms = (time.perf_counter() - start) * 1000
        return {
            "ok": False,
            "status": "ERR",
            "latency_ms": round(elapsed_ms, 1),
            "body": str(e)[:300],
        }


def main():
    results = []
    print(f"Running {len(TEST_SCENARIOS)} Spotify workflow scenarios...\n")

    for i, scenario in enumerate(TEST_SCENARIOS, start=1):
        if INTERACTIVE_TEST_MODE:
            input(f"Click 'Execute workflow' in n8n, then press Enter for #{i}...")

        res = send_scenario(WEBHOOK_URL, scenario)
        results.append((i, scenario, res))
        mark = "PASS" if res["ok"] else "FAIL"
        print(f"[{mark}] {scenario['name']}")
        print(f"       Status: {res['status']} | Latency: {res['latency_ms']} ms")
        print(f"       Expected: {scenario['expected']}")
        if res["body"]:
            print(f"       Response: {res['body']}")
        print()

        if not INTERACTIVE_TEST_MODE and i < len(TEST_SCENARIOS):
            time.sleep(1.5)

    passed_items = [(i, r) for i, _, r in results if r["ok"]]
    passed = len(passed_items)
    total = len(results)
    reliability = (passed / total) * 100 if total else 0
    avg_latency = sum(r["latency_ms"] for _, _, r in results) / total if total else 0

    saved_min = 0.0
    for idx, _ in passed_items:
        auto_min = (
            AUTOMATED_HUMAN_MINUTES_SENSITIVE
            if idx in SENSITIVE_SCENARIO_INDICES
            else AUTOMATED_HUMAN_MINUTES_ROUTINE
        )
        saved_min += MANUAL_MINUTES_PER_LEAD - auto_min

    avg_saved_per_pass = (saved_min / passed) if passed else 0.0

    print("=== SUMMARY ===")
    print(f"Reliability: {passed}/{total} ({reliability:.1f}%)")
    print(f"Avg Webhook Latency: {avg_latency:.1f} ms")
    print(
        f"Estimated Manual Time Saved (passed only): "
        f"{saved_min:.1f} min (~{avg_saved_per_pass:.1f} min/passed lead)"
    )


if __name__ == "__main__":
    main()
