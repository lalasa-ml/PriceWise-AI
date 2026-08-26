import logging

from services.ai_service import (
    identify_product_from_image,
    get_mock_competitor_prices,
    generate_pricing_recommendation,
)

logger = logging.getLogger(__name__)
def run_analysis(
    product_name: str,
    category: str,
    description: str | None,
    cost_price: float | None,
    image_url: str | None,
):
    logger.info("========== ANALYSIS START ==========")
    logger.info(f"Product: {product_name}")
    logger.info(f"Category: {category}")
    logger.info(f"Cost Price: {cost_price}")
    logger.info(f"Image URL: {image_url}")

    """
    Smart AI Pricing Pipeline

    Features
    --------
    ✔ Image identification
    ✔ Spelling correction
    ✔ Brand detection
    ✔ Generic product detection
    ✔ Similar-product competitor search
    ✔ AI pricing recommendation
    """

    # --------------------------------------------------
    # STEP 1 : Image Identification
    # --------------------------------------------------

    if image_url:

        logger.info("Image uploaded. Identifying product...")

        identified = identify_product_from_image(image_url)

        # Only replace fields that are missing
        if not product_name:
            product_name = identified.get(
                "product_name",
                product_name,
            )

        if not category or category == "other":
            category = identified.get(
                "category",
                category,
            )

        if not description:
            description = identified.get(
                "description",
                description,
            )

        logger.info(
            f"Detected Product: {product_name}"
        )

        logger.info(
            f"Detected Category: {category}"
        )
        logger.info(
            f"Using Product: {product_name}"
        )

        logger.info(
            f"Using Category: {category}"
        )

        logger.info(
            f"Using Description: {description}"
        )

    # --------------------------------------------------
    # STEP 2 : Fetch Competitor Prices
    # --------------------------------------------------

    competitor_prices = get_mock_competitor_prices(
        product_name=product_name,
        category=category,
        description=description,
    )
    logger.info("Competitor Prices:")
    logger.info(competitor_prices)

    # --------------------------------------------------
    # STEP 3 : Generate AI Pricing Recommendation
    # --------------------------------------------------

    recommendation = generate_pricing_recommendation(
        product_name=product_name,
        category=category,
        description=description,
        competitor_prices=competitor_prices,
        cost_price=cost_price,
    )
    logger.info("Recommendation:")
    logger.info(recommendation)
    logger.info("========== ANALYSIS END ==========")

    # --------------------------------------------------
    # STEP 4 : Return Response
    # --------------------------------------------------

    return {
        "product_name": recommendation.get(
            "corrected_product_name",
            product_name,
        ),
        "category": category,
        "description": description,
        "competitor_prices": competitor_prices,
        "recommendation": recommendation,
    }