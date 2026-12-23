"""Small, reproducible retrieval check; these are synthetic examples, not user-study data."""

from assistant import ask

CASES = [
    ("在马来西亚半岛每周工作时间最多几小时？", "employment", "employment_hours"),
    ("How many days of annual leave do I get?", "employment", "employment_annual_leave"),
    ("如何向劳工局投诉拖欠工资？", "employment", "employment_complaint"),
    ("What is the maternity leave period?", "employment", "employment_parental_leave"),
    ("JPJ 的不可和解传票要去哪里处理？", "traffic", "jpj_summons_types"),
    ("How can I pay a JPJ summons online?", "traffic", "jpj_payment_channels"),
    ("Can JPJ reduce my compound amount?", "traffic", "jpj_reduction"),
    ("PDRM 罚单上的车不是我的怎么办？", "traffic", "pdrm_wrong_vehicle"),
    ("沙巴的雇佣法规定每周工作几小时？", "employment", None),
    ("Can you help me with a divorce case?", "auto", None),
    ("How do I apply for a work visa?", "auto", None),
    ("怎么申请工作签证？", "employment", None),
    ("How can I pay my rent online?", "auto", None),
    ("How do I renew my JPJ driving licence online?", "traffic", None),
    ("Does the Employment Act apply in Penang?", "auto", "employment_scope"),
]


def main() -> None:
    passed = 0
    for question, domain, expected in CASES:
        actual = ask(question, domain)["topic_id"]
        okay = actual == expected
        passed += okay
        print(("PASS" if okay else "FAIL") + f"  expected={expected!r} actual={actual!r}  {question}")
    print(f"\n{passed}/{len(CASES)} synthetic examples passed")
    if passed != len(CASES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
