def test_analyze_creates_pending_quote_and_detects_mismatch(client) -> None:
    response = client.post(
        "/api/quotes/analyze",
        json={
            "raw_text": "客户：广州XX工程有限公司产品：护栏规格：1800mm × 1200mm"
            "数量：20套单价：380元/套客户填写总金额：6800元"
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDING_REVIEW"
    assert body["calculated_total_price"] == "7600"
    assert body["anomalies"][0]["difference"] == "800"
    assert "material" in body["missing_fields"]


def test_confirm_recalculates_derived_fields_and_preserves_ai_result(client) -> None:
    analyzed = client.post(
        "/api/quotes/analyze",
        json={"raw_text": "客户：测试公司产品：护栏数量：20套单价：10元"},
    ).json()
    response = client.put(
        f"/api/quotes/{analyzed['id']}/confirm",
        json={
            "confirmed_result": {
                **analyzed["ai_result"],
                "quantity": "30",
                "unit_price": "10",
                "customer_total_price": "300",
            }
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "CONFIRMED"
    assert body["calculated_total_price"] == "300"
    assert body["anomalies"] == []
    assert body["ai_result"]["quantity"] == "20"
    assert body["confirmed_result"]["quantity"] == "30"


def test_list_supports_status_filter(client) -> None:
    created = client.post(
        "/api/quotes/analyze",
        json={"raw_text": "客户：A公司产品：产品A"},
    ).json()
    client.put(
        f"/api/quotes/{created['id']}/confirm",
        json={"confirmed_result": created["ai_result"]},
    )
    response = client.get("/api/quotes", params={"status": "CONFIRMED"})
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["status"] == "CONFIRMED"


def test_rejects_duplicate_confirmation(client) -> None:
    created = client.post(
        "/api/quotes/analyze", json={"raw_text": "客户：A公司产品：产品A"}
    ).json()
    payload = {"confirmed_result": created["ai_result"]}
    assert client.put(f"/api/quotes/{created['id']}/confirm", json=payload).status_code == 200
    response = client.put(f"/api/quotes/{created['id']}/confirm", json=payload)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "INVALID_QUOTE_STATUS"


def test_rejects_blank_raw_text(client) -> None:
    response = client.post("/api/quotes/analyze", json={"raw_text": "   "})
    assert response.status_code == 422
