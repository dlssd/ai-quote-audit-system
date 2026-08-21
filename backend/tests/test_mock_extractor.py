from decimal import Decimal

from app.ai.mock_extractor import MockAIExtractor


def test_extracts_only_explicit_values_and_dimensions() -> None:
    result = MockAIExtractor().extract(
        "客户：广东天云工程有限公司产品：市政护栏规格：1800mm × 1200mm"
        "材质：304不锈钢数量：20套单价：380元/套客户填写总金额：7600元"
        "交货要求：本月底完成备注：表面喷涂黑色"
    )
    assert result.customer_name == "广东天云工程有限公司"
    assert result.length == Decimal("1800")
    assert result.height == Decimal("1200")
    assert result.quantity == Decimal("20")
    assert result.unit_price == Decimal("380")
    assert result.customer_total_price == Decimal("7600")
    assert result.surface_treatment == "表面喷涂黑色"


def test_absent_values_remain_none() -> None:
    result = MockAIExtractor().extract("客户：佛山XX公司产品：围栏数量：30套")
    assert result.unit_price is None
    assert result.customer_total_price is None
    assert result.material is None
    assert result.length is None
