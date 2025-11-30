import pytest


def test_vote_duplicate_detection(client, sample_poll_payload, create_poll):
    """Integration Test 1: Verify duplicate vote detection prevents multiple votes from same fingerprint"""
    created = create_poll(sample_poll_payload)
    poll_id = created["poll_id"]

    poll_resp = client.get(f"/api/polls/{poll_id}")
    option_id = poll_resp.get_json()["options"][0]["id"]

    headers = {"User-Agent": "pytest"}
    client.set_cookie(key="vfp", value="fingerprint-token", domain="localhost")

    first_vote = client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": option_id},
        headers=headers,
        environ_overrides={"REMOTE_ADDR": "203.0.113.10"},
    )
    assert first_vote.status_code == 200

    second_vote = client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": option_id},
        headers=headers,
        environ_overrides={"REMOTE_ADDR": "203.0.113.10"},
    )
    assert second_vote.status_code == 409
    assert second_vote.get_json()["error"] == "Duplicate vote detected"


def test_public_index_filters_private(client, sample_poll_payload, create_poll):
    """Integration Test 2: Verify that private polls are filtered from public listings"""
    create_poll(sample_poll_payload)

    private_payload = {
        "question": "Hidden poll?",
        "options": ["Yes", "No"],
        "is_public": False,
    }
    create_poll(private_payload)

    public_resp = client.get("/api/polls/public")
    assert public_resp.status_code == 200
    listings = public_resp.get_json()
    assert len(listings) == 1
    assert listings[0]["question"] == sample_poll_payload["question"]


def test_admin_delete_poll(client, sample_poll_payload, create_poll):
    """Integration Test 3: Verify admin can delete poll and all associated votes"""
    created = create_poll(sample_poll_payload)
    poll_id = created["poll_id"]
    admin_secret = created["admin_secret"]

    delete_resp = client.delete(
        f"/api/polls/{poll_id}",
        headers={"X-Admin-Secret": admin_secret},
    )
    assert delete_resp.status_code == 200

    missing_resp = client.get(f"/api/polls/{poll_id}")
    assert missing_resp.status_code == 404


def test_complete_poll_lifecycle(client, create_poll):
    """Integration Test 4: Test complete poll lifecycle from creation to voting to results"""
    # Create poll
    payload = {
        "question": "Best programming language?",
        "options": ["Python", "JavaScript", "Go", "Rust"],
        "is_public": True,
    }
    created = create_poll(payload)
    poll_id = created["poll_id"]
    
    # Get poll details
    poll_resp = client.get(f"/api/polls/{poll_id}")
    assert poll_resp.status_code == 200
    poll = poll_resp.get_json()
    
    # Cast votes from different fingerprints
    python_option = poll["options"][0]["id"]
    js_option = poll["options"][1]["id"]
    
    # Vote 1: Python
    vote1 = client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": python_option},
        environ_overrides={"REMOTE_ADDR": "192.168.1.1"},
    )
    assert vote1.status_code == 200
    
    # Vote 2: Python (different IP)
    vote2 = client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": python_option},
        environ_overrides={"REMOTE_ADDR": "192.168.1.2"},
    )
    assert vote2.status_code == 200
    
    # Vote 3: JavaScript
    vote3 = client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": js_option},
        environ_overrides={"REMOTE_ADDR": "192.168.1.3"},
    )
    assert vote3.status_code == 200
    
    # Get results
    results_resp = client.get(f"/api/polls/{poll_id}/results")
    assert results_resp.status_code == 200
    results = results_resp.get_json()
    
    # Verify vote counts and percentages
    python_result = next(opt for opt in results["options"] if opt["id"] == python_option)
    js_result = next(opt for opt in results["options"] if opt["id"] == js_option)
    
    assert python_result["votes"] == 2
    assert python_result["pct"] == 66.67
    assert js_result["votes"] == 1
    assert js_result["pct"] == 33.33


def test_admin_update_poll_visibility(client, sample_poll_payload, create_poll):
    """Integration Test 5: Test admin can update poll visibility from private to public"""
    # Create private poll
    private_payload = sample_poll_payload.copy()
    private_payload["is_public"] = False
    created = create_poll(private_payload)
    poll_id = created["poll_id"]
    admin_secret = created["admin_secret"]
    
    # Verify not in public listing
    public_resp = client.get("/api/polls/public")
    initial_listings = public_resp.get_json()
    assert not any(p["poll_id"] == poll_id for p in initial_listings)
    
    # Update to public
    update_resp = client.patch(
        f"/api/polls/{poll_id}",
        json={"is_public": True},
        headers={"X-Admin-Secret": admin_secret},
    )
    assert update_resp.status_code == 200
    
    # Verify now in public listing
    public_resp2 = client.get("/api/polls/public")
    updated_listings = public_resp2.get_json()
    assert any(p["poll_id"] == poll_id for p in updated_listings)


def test_admin_update_poll_question(client, sample_poll_payload, create_poll):
    """Integration Test 6: Test admin can update poll question"""
    created = create_poll(sample_poll_payload)
    poll_id = created["poll_id"]
    admin_secret = created["admin_secret"]
    
    new_question = "What's your favorite code editor (updated)?"
    update_resp = client.patch(
        f"/api/polls/{poll_id}",
        json={"question": new_question},
        headers={"X-Admin-Secret": admin_secret},
    )
    assert update_resp.status_code == 200
    
    # Verify question was updated
    poll_resp = client.get(f"/api/polls/{poll_id}")
    poll = poll_resp.get_json()
    assert poll["question"] == new_question


def test_unauthorized_admin_actions(client, sample_poll_payload, create_poll):
    """Integration Test 7: Test unauthorized users cannot perform admin actions"""
    created = create_poll(sample_poll_payload)
    poll_id = created["poll_id"]
    
    # Try to update with wrong admin secret
    update_resp = client.patch(
        f"/api/polls/{poll_id}",
        json={"question": "Hacked question"},
        headers={"X-Admin-Secret": "wrong-secret-12345"},
    )
    assert update_resp.status_code == 403
    
    # Try to update with empty admin secret
    update_resp2 = client.patch(
        f"/api/polls/{poll_id}",
        json={"question": "Hacked question"},
        headers={"X-Admin-Secret": ""},
    )
    assert update_resp2.status_code == 403
    
    # Try to delete with wrong admin secret
    delete_resp = client.delete(
        f"/api/polls/{poll_id}",
        headers={"X-Admin-Secret": "wrong-secret-67890"},
    )
    assert delete_resp.status_code == 403
    
    # Verify poll was not modified
    poll_resp = client.get(f"/api/polls/{poll_id}")
    poll = poll_resp.get_json()
    assert poll["question"] == sample_poll_payload["question"]


def test_public_polls_sorting_by_votes(client, create_poll):
    """Integration Test 8: Test public polls can be sorted by top votes"""
    # Create multiple polls with different vote counts
    poll1 = create_poll({
        "question": "Poll 1",
        "options": ["A", "B"],
        "is_public": True,
    })
    poll2 = create_poll({
        "question": "Poll 2",
        "options": ["C", "D"],
        "is_public": True,
    })
    poll3 = create_poll({
        "question": "Poll 3",
        "options": ["E", "F"],
        "is_public": True,
    })
    
    # Get polls and vote
    poll1_data = client.get(f"/api/polls/{poll1['poll_id']}").get_json()
    poll2_data = client.get(f"/api/polls/{poll2['poll_id']}").get_json()
    poll3_data = client.get(f"/api/polls/{poll3['poll_id']}").get_json()
    
    # Poll 1: 3 votes
    for i in range(3):
        client.post(
            f"/api/polls/{poll1['poll_id']}/votes",
            json={"option_id": poll1_data["options"][0]["id"]},
            environ_overrides={"REMOTE_ADDR": f"10.0.0.{i}"},
        )
    
    # Poll 2: 5 votes (most popular)
    for i in range(5):
        client.post(
            f"/api/polls/{poll2['poll_id']}/votes",
            json={"option_id": poll2_data["options"][0]["id"]},
            environ_overrides={"REMOTE_ADDR": f"10.0.1.{i}"},
        )
    
    # Poll 3: 1 vote
    client.post(
        f"/api/polls/{poll3['poll_id']}/votes",
        json={"option_id": poll3_data["options"][0]["id"]},
        environ_overrides={"REMOTE_ADDR": "10.0.2.0"},
    )
    
    # Get public polls sorted by top
    top_resp = client.get("/api/polls/public?sort=top")
    assert top_resp.status_code == 200
    top_polls = top_resp.get_json()
    
    # Verify sorting (poll2 should be first with 5 votes)
    assert len(top_polls) >= 3
    assert top_polls[0]["poll_id"] == poll2["poll_id"]
    assert top_polls[1]["poll_id"] == poll1["poll_id"]


def test_vote_count_persistence_across_requests(client, sample_poll_payload, create_poll):
    """Integration Test 9: Test vote counts persist correctly across multiple requests"""
    created = create_poll(sample_poll_payload)
    poll_id = created["poll_id"]
    
    # Get initial poll
    poll = client.get(f"/api/polls/{poll_id}").get_json()
    option1_id = poll["options"][0]["id"]
    option2_id = poll["options"][1]["id"]
    
    # Cast votes
    client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": option1_id},
        environ_overrides={"REMOTE_ADDR": "172.16.0.1"},
    )
    client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": option1_id},
        environ_overrides={"REMOTE_ADDR": "172.16.0.2"},
    )
    client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": option2_id},
        environ_overrides={"REMOTE_ADDR": "172.16.0.3"},
    )
    
    # Check results multiple times
    for _ in range(3):
        results = client.get(f"/api/polls/{poll_id}/results").get_json()
        opt1 = next(o for o in results["options"] if o["id"] == option1_id)
        opt2 = next(o for o in results["options"] if o["id"] == option2_id)
        assert opt1["votes"] == 2
        assert opt2["votes"] == 1


def test_share_url_generation(client, sample_poll_payload, create_poll):
    """Integration Test 10: Test share URL is correctly generated and accessible"""
    created = create_poll(sample_poll_payload)
    poll_id = created["poll_id"]
    share_url = created["share_url"]
    
    # Verify share URL format
    assert poll_id in share_url
    assert share_url.startswith("http")
    
    # Verify poll can be accessed
    poll_resp = client.get(f"/api/polls/{poll_id}")
    assert poll_resp.status_code == 200
    poll = poll_resp.get_json()
    assert "share_url" in poll
    assert poll["share_url"] == share_url
