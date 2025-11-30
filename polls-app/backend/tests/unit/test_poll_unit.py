import pytest


def test_create_poll_success(client, sample_poll_payload, create_poll):
    """Test 1: Successfully create a poll with valid data"""
    data = create_poll(sample_poll_payload)

    poll_id = data["poll_id"]
    get_resp = client.get(f"/api/polls/{poll_id}")
    assert get_resp.status_code == 200
    poll_doc = get_resp.get_json()
    assert poll_doc["question"] == sample_poll_payload["question"]
    assert len(poll_doc["options"]) == len(sample_poll_payload["options"])


def test_create_poll_missing_question(client):
    """Test 2: Create poll fails when question is missing"""
    payload = {
        "options": ["Option 1", "Option 2"],
        "is_public": True,
    }
    resp = client.post("/api/polls", json=payload)
    assert resp.status_code == 400
    data = resp.get_json()
    assert "error" in data
    assert "Question is required" in data["error"]


def test_create_poll_empty_options(client, sample_poll_payload):
    """Test 3: Create poll fails when options list is empty"""
    payload = sample_poll_payload.copy()
    payload["options"] = []
    resp = client.post("/api/polls", json=payload)
    assert resp.status_code == 400
    data = resp.get_json()
    assert "error" in data
    assert "At least two options are required" in data["error"]


def test_create_poll_insufficient_options(client, sample_poll_payload):
    """Test 4: Create poll fails with less than 2 options"""
    payload = sample_poll_payload.copy()
    payload["options"] = ["Only one option"]
    resp = client.post("/api/polls", json=payload)
    assert resp.status_code == 400
    data = resp.get_json()
    assert "error" in data
    assert "At least two options are required" in data["error"]


def test_vote_on_poll_success(client, sample_poll_payload, create_poll):
    """Test 5: Successfully vote on a poll"""
    data = create_poll(sample_poll_payload)
    poll_id = data["poll_id"]
    
    # Get the poll to find a valid option_id
    get_resp = client.get(f"/api/polls/{poll_id}")
    poll = get_resp.get_json()
    option_id = poll["options"][0]["id"]
    
    # Cast a vote
    vote_resp = client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": option_id}
    )
    assert vote_resp.status_code == 200
    vote_data = vote_resp.get_json()
    assert vote_data["ok"] is True


def test_vote_invalid_option(client, sample_poll_payload, create_poll):
    """Test 6: Vote fails with invalid option_id"""
    data = create_poll(sample_poll_payload)
    poll_id = data["poll_id"]
    
    vote_resp = client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": "invalid-option-id"}
    )
    assert vote_resp.status_code == 400
    vote_data = vote_resp.get_json()
    assert "error" in vote_data
    assert "Invalid option" in vote_data["error"]


def test_get_poll_results(client, sample_poll_payload, create_poll):
    """Test 7: Get poll results with vote percentages"""
    data = create_poll(sample_poll_payload)
    poll_id = data["poll_id"]
    
    # Get the poll and cast some votes
    get_resp = client.get(f"/api/polls/{poll_id}")
    poll = get_resp.get_json()
    option_id = poll["options"][0]["id"]
    
    # Cast a vote
    client.post(
        f"/api/polls/{poll_id}/votes",
        json={"option_id": option_id}
    )
    
    # Get results
    results_resp = client.get(f"/api/polls/{poll_id}/results")
    assert results_resp.status_code == 200
    results = results_resp.get_json()
    assert "question" in results
    assert "options" in results
    assert results["question"] == sample_poll_payload["question"]
    # Check that the voted option has percentage
    voted_option = next(opt for opt in results["options"] if opt["id"] == option_id)
    assert voted_option["votes"] == 1
    assert voted_option["pct"] == 100.0


def test_get_public_polls(client, sample_poll_payload, create_poll):
    """Test 8: Get list of public polls"""
    # Create a public poll
    public_payload = sample_poll_payload.copy()
    public_payload["is_public"] = True
    create_poll(public_payload)
    
    # Get public polls
    resp = client.get("/api/polls/public")
    assert resp.status_code == 200
    polls = resp.get_json()
    assert isinstance(polls, list)
    assert len(polls) >= 1
    # Check that all returned polls have required fields
    for poll in polls:
        assert "poll_id" in poll
        assert "question" in poll
        assert "options" in poll
        assert poll["is_public"] is True


def test_get_poll_not_found(client):
    """Test 9: Get non-existent poll returns 404"""
    resp = client.get("/api/polls/non-existent-poll-id")
    assert resp.status_code == 404
    data = resp.get_json()
    assert "error" in data
    assert "Poll not found" in data["error"]


def test_health_endpoint(client):
    """Test 10: Health endpoint returns ok"""
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["ok"] is True
