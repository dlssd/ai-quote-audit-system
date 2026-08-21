def _analyze(client, raw_text: str) -> dict:
    response = client.post("/api/quotes/analyze", json={"raw_text": raw_text})
    assert response.status_code == 201
    return response.json()


def _confirm(client, analyzed: dict, changes: dict) -> dict:
    confirmed_result = {**analyzed["ai_result"], **changes}
    response = client.put(
        f"/api/quotes/{analyzed['id']}/confirm",
        json={"confirmed_result": confirmed_result},
    )
    assert response.status_code == 200
    return response.json()


def test_confirm_recalculates_after_quantity_is_changed(client) -> None:
    analyzed = _analyze(
        client,
        "客户：测试客户产品：护栏数量：20套单价：380元/套"
        "客户填写总金额：7600元",
    )
    assert analyzed["calculated_total_price"] == "7600"

    confirmed = _confirm(client, analyzed, {"quantity": "25"})

    assert confirmed["confirmed_result"]["quantity"] == "25"
    assert confirmed["calculated_total_price"] == "9500"
    assert confirmed["customer_total_price"] == "7600"
    assert confirmed["anomalies"][0]["difference"] == "1900"
    assert confirmed["ai_result"]["quantity"] == "20"


def test_confirm_recalculates_after_missing_unit_price_is_added(client) -> None:
    analyzed = _analyze(
        client,
        "客户：测试客户产品：围栏数量：30套",
    )
    assert analyzed["ai_result"]["unit_price"] is None
    assert "unit_price" in analyzed["missing_fields"]
    assert analyzed["calculated_total_price"] is None

    confirmed = _confirm(client, analyzed, {"unit_price": "380"})

    assert confirmed["confirmed_result"]["unit_price"] == "380"
    assert confirmed["calculated_total_price"] == "11400"
    assert "unit_price" not in confirmed["missing_fields"]
    assert confirmed["ai_result"]["unit_price"] is None


def test_confirm_clears_total_after_unit_price_is_removed(client) -> None:
    analyzed = _analyze(
        client,
        "客户：测试客户产品：护栏数量：20套单价：380元/套",
    )
    assert analyzed["calculated_total_price"] == "7600"

    confirmed = _confirm(client, analyzed, {"unit_price": None})

    assert confirmed["confirmed_result"]["unit_price"] is None
    assert confirmed["calculated_total_price"] is None
    assert "unit_price" in confirmed["missing_fields"]
    assert confirmed["ai_result"]["unit_price"] == "380"
