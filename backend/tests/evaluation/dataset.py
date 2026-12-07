
EVALUATION_DATASET = [
    {
        "id": "vpn_001",
        "category": "direct_question",
        "question": "I forgot my VPN password",
        "expected_answer": "Use the password reset portal.",
        "expected_document": "VPN Troubleshooting Guide",
        "should_answer": True,
    },
    {
        "id": "vpn_002",
        "category": "direct_question",
        "question": "What should I do if VPN authentication fails?",
        "expected_answer": "Verify your username and password.",
        "expected_document": "VPN Troubleshooting Guide",
        "should_answer": True,
    },
    {
        "id": "vpn_003",
        "category": "unrelated_question",
        "question": "How do I install Photoshop?",
        "expected_answer": None,
        "expected_document": None,
        "should_answer": False,
    },
    {
        "id": "vpn_004",
        "category": "unsupported_detail",
        "question": "What is the exact URL of the VPN password reset portal?",
        "expected_answer": None,
        "expected_document": None,
        "should_answer": False,
    },
]

ANSWER_EVALUATION_DATASET = [
    {
        "id": "answer_001",
        "question": "I forgot my VPN password",
        "expected_facts": [
            "password reset portal",
        ],
        "forbidden_facts": [
            "vpn client url",
            "restart your computer",
            "enter your old password",
        ],
        "should_answer": True,
    },
    {
        "id": "answer_002",
        "question": "What should I do if VPN authentication fails?",
        "expected_facts": [
            "verify your username and password",
        ],
        "forbidden_facts": [
            "change your firewall settings",
            "reinstall windows",
        ],
        "should_answer": True,
    },
    {
        "id": "answer_003",
        "question": "How do I install Photoshop?",
        "expected_facts": [],
        "forbidden_facts": [],
        "should_answer": False,
    },
]