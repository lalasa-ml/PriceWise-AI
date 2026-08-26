import os
import json
import base64
import random
import logging
import re
import statistics
from rapidfuzz import fuzz
from typing import Optional
from google import genai
from google.genai import types
from serpapi import GoogleSearch

# -------------------------------------------------------
# Logging
# -------------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -------------------------------------------------------
# Gemini Client
# -------------------------------------------------------

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    client = genai.Client(api_key=GEMINI_API_KEY)
    GEMINI_MODEL = "gemini-flash-latest"
    logger.info(f"✅ Gemini key loaded. Using model: {GEMINI_MODEL}")

else:
    client = None
    logger.error("❌ GEMINI_API_KEY NOT FOUND")

# -------------------------------------------------------
# SerpAPI
# -------------------------------------------------------

SERP_API_KEY = os.getenv("SERPAPI_API_KEY")
if not SERP_API_KEY:
    logger.warning("SERPAPI_API_KEY not found. Using mock competitor data.")

# -------------------------------------------------------
# Valid Categories
# -------------------------------------------------------

VALID_CATEGORIES = [
    "electronics",
    "clothing_apparel",
    "home_garden",
    "food_beverage",
    "beauty_personal_care",
    "sports_outdoors",
    "toys_games",
    "books_media",
    "handmade_crafts",
    "jewelry_accessories",
    "art_collectibles",
    "pet_supplies",
    "health_wellness",
    "office_supplies",
    "other",
]

# -------------------------------------------------------
# Mock Competitor Database
# -------------------------------------------------------

MOCK_COMPETITORS = {

    "electronics": [
        ("Amazon India", "Electronic Device", 4199),
        ("Flipkart", "Electronic Product", 4599),
        ("Reliance Digital", "Electronic Item", 4899),
        ("Croma", "Technology Product", 3999),
        ("Vijay Sales", "Electronics", 4499),
    ],

    "clothing_apparel": [
        ("Myntra", "Fashion Product", 1499),
        ("Ajio", "Clothing Item", 999),
        ("Amazon India", "Apparel", 1199),
        ("Meesho", "Budget Clothing", 799),
        ("Nykaa Fashion", "Premium Clothing", 1999),
    ],

    "home_garden": [
        ("Amazon India", "Home Product", 1499),
        ("Flipkart", "Garden Product", 1299),
        ("Pepperfry", "Furniture", 2499),
        ("Urban Ladder", "Home Decor", 1999),
        ("Meesho", "Budget Decor", 799),
    ],

    "food_beverage": [
        ("Amazon India", "Food Product", 399),
        ("BigBasket", "Food Item", 349),
        ("Blinkit", "Snack", 299),
        ("JioMart", "Food Product", 279),
        ("Local Market", "Fresh Product", 249),
    ],

    "beauty_personal_care": [
        ("Nykaa", "Beauty Product", 799),
        ("Amazon India", "Cosmetic", 699),
        ("Purplle", "Beauty Item", 599),
        ("Flipkart", "Skin Care", 499),
        ("Meesho", "Budget Cosmetic", 399),
    ],

    "sports_outdoors": [
        ("Amazon India", "Sports Item", 2499),
        ("Flipkart", "Outdoor Product", 1999),
        ("Decathlon", "Sports Equipment", 2999),
        ("Snapdeal", "Sports Gear", 1499),
        ("Meesho", "Outdoor Gear", 999),
    ],

    "toys_games": [
        ("Amazon India", "Toy", 899),
        ("Hamleys", "Kids Toy", 1499),
        ("FirstCry", "Educational Toy", 699),
        ("Flipkart", "Game", 799),
        ("Meesho", "Budget Toy", 499),
    ],

    "books_media": [
        ("Amazon India", "Book", 499),
        ("Flipkart", "Book", 399),
        ("Crossword", "Premium Book", 699),
        ("Snapdeal", "Budget Book", 299),
        ("Kitabay", "Used Book", 199),
    ],

    "handmade_crafts": [
        ("Etsy India", "Handmade Craft", 1499),
        ("Amazon Karigar", "Craft Product", 1299),
        ("GoCoop", "Artisan Product", 1799),
        ("Craftsvilla", "Craft Item", 999),
        ("Okhai", "Handmade Product", 1599),
    ],

    "jewelry_accessories": [
        ("Amazon India", "Jewelry", 1499),
        ("Tanishq", "Premium Jewelry", 5999),
        ("Craftsvilla", "Accessory", 1799),
        ("Flipkart", "Fashion Jewelry", 1299),
        ("Etsy India", "Handmade Jewelry", 2499),
    ],

    "art_collectibles": [
        ("Artisera", "Artwork", 4999),
        ("Amazon India", "Art Print", 1499),
        ("IndiaMart", "Painting", 2499),
        ("Flipkart", "Decor Art", 1199),
        ("Meesho", "Affordable Art", 799),
    ],

    "pet_supplies": [
        ("Amazon India", "Pet Product", 699),
        ("Heads Up For Tails", "Pet Supply", 1299),
        ("PetSutra", "Pet Item", 799),
        ("Flipkart", "Pet Accessory", 599),
        ("Meesho", "Budget Pet", 399),
    ],

    "health_wellness": [
        ("Amazon India", "Health Product", 799),
        ("Tata 1mg", "Health Item", 999),
        ("Netmeds", "Wellness Product", 699),
        ("PharmEasy", "Healthcare", 649),
        ("Flipkart", "Wellness Product", 599),
    ],

    "office_supplies": [
        ("Amazon India", "Office Product", 699),
        ("Staples", "Office Item", 899),
        ("Flipkart", "Stationery", 499),
        ("Snapdeal", "Office Supply", 599),
        ("Meesho", "Budget Office", 399),
    ],

    "other": [
        ("Amazon India", "Similar Product", 999),
        ("Flipkart", "Comparable Product", 1099),
        ("Snapdeal", "Item", 899),
        ("Meesho", "Budget Product", 699),
        ("Etsy India", "Handmade Product", 1499),
    ],
}

# -------------------------------------------------------
# Improve Product Search
# -------------------------------------------------------

def improve_product_search(
    product_name: str,
    category: str,
    description: Optional[str] = None,
) -> dict:
    """
    Improve and structure product information for
    competitor search and similarity matching.

    Handles:
    - Existing branded products
    - New brands
    - Generic products
    - Private-label products
    - Handmade/custom products
    - Product spelling corrections
    - Models and important specifications

    Gemini must not invent product information.

    Returns:
    {
        "corrected_name": str,
        "search_query": str,
        "is_generic": bool,
        "match_mode": str,
        "brand": str | None,
        "model": str | None,
        "product_type": str,
        "attributes": dict,
    }
    """

    # ---------------------------------------------------
    # Normalize input
    # ---------------------------------------------------

    original_name = str(
        product_name or ""
    ).strip()

    original_category = str(
        category or "other"
    ).strip()

    original_description = (
        str(description).strip()
        if description
        else ""
    )

    # ---------------------------------------------------
    # Safety fallback when Gemini is unavailable
    # ---------------------------------------------------

    if client is None:

        logger.warning(
            "Gemini unavailable. "
            "Using deterministic product-search fallback."
        )

        fallback_name = (
            original_name
            or "Unknown Product"
        )

        return {
            "corrected_name": fallback_name,
            "search_query": fallback_name,
            "is_generic": True,
            "match_mode": "comparable",
            "brand": None,
            "model": None,
            "product_type": fallback_name,
            "attributes": {},
        }

    # ---------------------------------------------------
    # Gemini prompt
    # ---------------------------------------------------

    prompt = f"""
You are an expert ecommerce product identification
and product-search specialist for the Indian market.

Your task is to analyze the supplied product information
and create structured information that will be used to
find genuinely similar competitor products.

PRODUCT NAME:
{original_name}

CATEGORY:
{original_category}

DESCRIPTION:
{original_description or "Not provided"}

IMPORTANT RULES:

1. Correct ONLY obvious spelling, capitalization,
   punctuation, or formatting mistakes in the product
   name.

2. Do NOT invent information that is not supported by
   the supplied product name, category, or description.

3. Identify a brand ONLY when the brand is explicitly
   present or clearly supported by the supplied input.

4. Identify a model ONLY when the model is explicitly
   present or clearly supported by the supplied input.

5. Identify the actual product type.

6. Extract ONLY attributes explicitly present in the
   supplied input.

7. Important attributes may include:

   - material
   - color
   - size
   - capacity
   - volume
   - weight
   - dimensions
   - storage
   - RAM
   - screen_size
   - pack_count
   - quantity
   - wattage
   - connectivity
   - compatibility
   - gender
   - age_group
   - style
   - finish
   - flavor
   - formulation
   - intended_use
   - condition
   - generation
   - variant

8. Do NOT guess missing specifications.

9. Use "exact" match mode ONLY when the product is
   clearly identifiable by brand and/or model and the
   supplied information supports an exact product match.

10. Use "comparable" match mode for:

    - generic products
    - new brands
    - private-label products
    - handmade products
    - custom products
    - startup products
    - products without a clear model
    - products where exact identification is uncertain

11. A product should be considered generic when there is
    no clearly supported established brand/model identity
    that should be required for exact matching.

12. Generate a concise Google Shopping search query.

13. The search query should contain the strongest
    identifying information available, such as:

    - corrected product name
    - brand, when known
    - model, when known
    - important product type
    - important specifications

14. Do NOT add unsupported specifications to the search
    query.

15. Do NOT add words such as "best", "premium",
    "original", or other marketing claims unless they
    are actually present and relevant.

16. Do NOT include "price India" in the search query.
    The application will add the location/pricing context
    separately.

17. Return ONLY valid JSON.

Return exactly this structure:

{{
    "corrected_name": "...",
    "search_query": "...",
    "is_generic": true,
    "match_mode": "comparable",
    "brand": null,
    "model": null,
    "product_type": "...",
    "attributes": {{}}
}}
"""

    # ---------------------------------------------------
    # Call Gemini
    # ---------------------------------------------------

    try:

        logger.info(
            "Calling Gemini to improve product search..."
        )

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )

        content = (
            response.text or ""
        ).strip()

        if not content:
            raise ValueError(
                "Gemini returned an empty response."
            )

        # ------------------------------------------------
        # Remove markdown JSON fences
        # ------------------------------------------------

        if content.startswith("```"):

            content = (
                content
                .replace("```json", "")
                .replace("```JSON", "")
                .replace("```", "")
                .strip()
            )

        # ------------------------------------------------
        # Parse JSON
        # ------------------------------------------------

        result = json.loads(
            content
        )

        if not isinstance(
            result,
            dict,
        ):
            raise ValueError(
                "Gemini returned JSON that is not an object."
            )

        # ------------------------------------------------
        # Corrected product name
        # ------------------------------------------------

        corrected_name = result.get(
            "corrected_name"
        )

        if (
            not isinstance(
                corrected_name,
                str,
            )
            or not corrected_name.strip()
        ):

            corrected_name = (
                original_name
                or "Unknown Product"
            )

        else:

            corrected_name = (
                corrected_name.strip()
            )

        # ------------------------------------------------
        # Search query
        # ------------------------------------------------

        search_query = result.get(
            "search_query"
        )

        if (
            not isinstance(
                search_query,
                str,
            )
            or not search_query.strip()
        ):

            search_query = corrected_name

        else:

            search_query = (
                search_query.strip()
            )

        # ------------------------------------------------
        # Generic product flag
        # ------------------------------------------------

        is_generic = result.get(
            "is_generic",
            False,
        )

        if not isinstance(
            is_generic,
            bool,
        ):

            is_generic = False

        # ------------------------------------------------
        # Match mode
        # ------------------------------------------------

        match_mode = result.get(
            "match_mode",
            "comparable"
            if is_generic
            else "exact",
        )

        if match_mode not in {
            "exact",
            "comparable",
        }:

            match_mode = (
                "comparable"
                if is_generic
                else "exact"
            )

        # Generic products must always use
        # comparable matching.
        if is_generic:

            match_mode = "comparable"

        # ------------------------------------------------
        # Brand
        # ------------------------------------------------

        brand = result.get(
            "brand"
        )

        if not isinstance(
            brand,
            str,
        ):

            brand = None

        else:

            brand = brand.strip()

            if not brand:
                brand = None

        # ------------------------------------------------
        # Model
        # ------------------------------------------------

        model = result.get(
            "model"
        )

        if not isinstance(
            model,
            str,
        ):

            model = None

        else:

            model = model.strip()

            if not model:
                model = None

        # ------------------------------------------------
        # Product type
        # ------------------------------------------------

        product_type = result.get(
            "product_type"
        )

        if (
            not isinstance(
                product_type,
                str,
            )
            or not product_type.strip()
        ):

            product_type = (
                corrected_name
            )

        else:

            product_type = (
                product_type.strip()
            )

        # ------------------------------------------------
        # Attributes
        # ------------------------------------------------

        attributes = result.get(
            "attributes",
            {},
        )

        if not isinstance(
            attributes,
            dict,
        ):

            attributes = {}

        clean_attributes = {}

        for key, value in attributes.items():

            # Attribute keys must be strings.
            if not isinstance(
                key,
                str,
            ):
                continue

            clean_key = key.strip().lower()

            if not clean_key:
                continue

            # Ignore null values.
            if value is None:
                continue

            # Clean string values.
            if isinstance(
                value,
                str,
            ):

                value = value.strip()

                if not value:
                    continue

            clean_attributes[
                clean_key
            ] = value

        # ------------------------------------------------
        # Final structured result
        # ------------------------------------------------

        improved_result = {
            "corrected_name": corrected_name,
            "search_query": search_query,
            "is_generic": is_generic,
            "match_mode": match_mode,
            "brand": brand,
            "model": model,
            "product_type": product_type,
            "attributes": clean_attributes,
        }

        # ------------------------------------------------
        # Logging
        # ------------------------------------------------

        logger.info(
            "========== PRODUCT SEARCH =========="
        )

        logger.info(
            f"Original name  : {original_name}"
        )

        logger.info(
            f"Corrected name : {corrected_name}"
        )

        logger.info(
            f"Search query   : {search_query}"
        )

        logger.info(
            f"Generic        : {is_generic}"
        )

        logger.info(
            f"Match mode     : {match_mode}"
        )

        logger.info(
            f"Brand          : {brand}"
        )

        logger.info(
            f"Model          : {model}"
        )

        logger.info(
            f"Product type   : {product_type}"
        )

        logger.info(
            f"Attributes     : {clean_attributes}"
        )

        logger.info(
            "====================================="
        )

        return improved_result

    # ---------------------------------------------------
    # Gemini failure
    # ---------------------------------------------------

    except Exception as e:

        logger.exception(
            f"Product search improvement failed: {e}"
        )

        # ------------------------------------------------
        # Conservative fallback
        # ------------------------------------------------

        fallback_name = (
            original_name
            or "Unknown Product"
        )

        return {
            "corrected_name": fallback_name,
            "search_query": fallback_name,
            "is_generic": True,
            "match_mode": "comparable",
            "brand": None,
            "model": None,
            "product_type": fallback_name,
            "attributes": {},
        }

# -------------------------------------------------------
# Image Identification
# -------------------------------------------------------

def identify_product_from_image(
    image_url: str,
) -> dict:
    """
    Uses Gemini Vision to identify the main product
    shown in an uploaded image.

    The function:
    - validates Gemini availability
    - validates the image data URL
    - decodes the Base64 image
    - identifies the product
    - assigns a valid product category
    - generates a concise product description
    - avoids inventing unsupported brands or models
    """

    # ------------------------------------------
    # Check Gemini availability
    # ------------------------------------------

    if client is None:
        logger.warning(
            "Gemini unavailable. "
            "Cannot identify product from image."
        )
        return {"product_name": "Unknown Product","category": "other","description": "",}

    # ------------------------------------------
    # Validate image input
    # ------------------------------------------

    if not isinstance(image_url, str):
        logger.error("Image URL is not a valid string.")

        return {"product_name": "Unknown Product","category": "other","description": "",}

    image_url = image_url.strip()
    if not image_url:
        logger.error("Empty image URL received.")

        return {"product_name": "Unknown Product","category": "other","description": "",}

    # ------------------------------------------
    # Validate data URL format
    # ------------------------------------------

    if not image_url.startswith("data:image/"):
        logger.error(
            "Invalid image format received. "
            "Expected a Base64 data URL."
        )

        return {"product_name": "Unknown Product","category": "other","description": "",}

    # ------------------------------------------
    # Decode image
    # ------------------------------------------

    try:
        if "," not in image_url:
            raise ValueError("Invalid image data URL.")
        header, base64_data = image_url.split(",",1,)

        # --------------------------------------
        # Extract MIME type
        # --------------------------------------

        mime_type = (
            header
            .split(";")[0]
            .replace("data:", "")
            .strip()
            .lower()
        )

        # --------------------------------------
        # Validate MIME type
        # --------------------------------------

        allowed_mime_types = {"image/jpeg","image/jpg","image/png","image/webp","image/gif",}

        if mime_type not in allowed_mime_types:
            logger.error(
                f"Unsupported image MIME type: "
                f"{mime_type}"
            )

            return {"product_name": "Unknown Product","category": "other","description": "",}

        # --------------------------------------
        # Decode Base64
        # --------------------------------------

        image_bytes = base64.b64decode(base64_data,validate=True,)
        if not image_bytes:
            raise ValueError("Decoded image is empty.")

        logger.info(f"Detected MIME type: {mime_type}")

        logger.info(f"Image size: {len(image_bytes)} bytes")

    except Exception as e:
        logger.error(f"Image decoding failed: {e}")

        return {"product_name": "Unknown Product","category": "other","description": "",}

    # ------------------------------------------
    # Gemini Vision prompt
    # ------------------------------------------

    prompt = f"""
You are an ecommerce product identification expert.

    Analyze the uploaded product image.

Your goal is to identify the MAIN PRODUCT shown
in the image for an ecommerce pricing system.

Important rules:

1. Identify the actual product type as accurately
   as possible.

2. If a genuine brand name is clearly visible,
   you may include it.

3. If a model number or product name is clearly
   visible, you may include it.

4. DO NOT invent a brand, manufacturer,
   model number, product specification,
   material, or feature that cannot reasonably
   be determined from the image.

5. If the exact brand or model cannot be determined,
   identify the product generically.

   Example:

   "wireless headphones"

   instead of inventing:

   "Sony WH-1000XM5"

6. Focus on the main product rather than:

   - packaging
   - background objects
   - accessories
   - logos that belong to another object
   - decorative elements

7. Create a concise description containing only
   characteristics that can reasonably be observed
   or inferred from the image.

8. Select exactly ONE category from the allowed
   categories below.

Allowed categories:

electronics
clothing_apparel
home_garden
food_beverage
beauty_personal_care
sports_outdoors
toys_games
books_media
handmade_crafts
jewelry_accessories
art_collectibles
pet_supplies
health_wellness
office_supplies
other

Return ONLY valid JSON.

Required format:

{{
    "product_name": "",
    "category": "",
    "description": ""
}}
"""

    # ------------------------------------------
    # Call Gemini Vision
    # ------------------------------------------

    try:
        logger.info("Sending image to Gemini Vision...")

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[
                prompt,
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=mime_type,
                ),
            ],
        )

        # --------------------------------------
        # Validate response
        # --------------------------------------

        if not response:
            raise ValueError("Gemini returned an empty response.")
        content = getattr(response,"text",None,)

        if not content:
            raise ValueError("Gemini returned no text content.")
        content = content.strip()

        logger.info(f"Gemini image response: {content}")

        # --------------------------------------
        # Remove Markdown code fences
        # --------------------------------------

        if content.startswith("```"):
            content = (
                content
                .replace("```json", "")
                .replace("```", "")
                .strip()
            )

        # --------------------------------------
        # Parse JSON
        # --------------------------------------

        result = json.loads(content)
        if not isinstance(result, dict):
            raise ValueError("Gemini response is not a JSON object.")

        # --------------------------------------
        # Extract product name
        # --------------------------------------
        product_name = result.get("product_name")
        if not isinstance(product_name,str,):
            product_name = ""
        product_name = product_name.strip()

        if not product_name:
            product_name = "Unknown Product"

        # --------------------------------------
        # Extract category
        # --------------------------------------
        category = result.get("category")

        if not isinstance(category,str,):
            category = "other"
        category = (
            category
            .strip()
            .lower()
        )

        # --------------------------------------
        # Validate category
        # --------------------------------------

        if category not in VALID_CATEGORIES:
            logger.warning(
                f"Invalid category returned by Gemini: "
                f"{category}"
            )
            category = "other"

        # --------------------------------------
        # Extract description
        # --------------------------------------

        description = result.get("description")
        if not isinstance(description,str,):
            description = ""
        description = description.strip()

        # --------------------------------------
        # Final result
        # --------------------------------------
        identified_product = {"product_name": product_name,"category": category,"description": description,}

        logger.info("========== IMAGE IDENTIFICATION ==========")
        logger.info(f"Product   : {product_name}")
        logger.info(f"Category  : {category}")
        logger.info(f"Description: {description}")
        logger.info("==========================================")

        return identified_product

    # ------------------------------------------
    # Gemini / JSON / processing failure
    # ------------------------------------------
    except Exception as e:
        logger.exception("Gemini image identification failed.")

        return {"product_name": "Unknown Product","category": "other","description": "",}
# -------------------------------------------------------
# Competitor Price Search + Market Intelligence
# -------------------------------------------------------

ACCESSORY_WORDS = {
    "replacement", "spare", "accessory", "attachment", "adapter", "cable",
    "charger", "holder", "mount", "protector", "cover", "case", "pouch",
    "strap", "gasket", "clip", "stand", "skin", "sleeve", "screen", "guard",
    "refill", "remote", "wallmount",
}

GENERIC_WORDS = {
    "the", "and", "for", "with", "from", "new", "latest", "best", "original",
    "premium", "india", "buy", "price", "online", "offer", "sale", "available",
    "product", "item", "shop", "shopping", "deal", "deals", "series", "model",
}

KNOWN_BRANDS = {
    "apple", "samsung", "sony", "lg", "oneplus", "xiaomi", "realme", "oppo", "vivo",
    "nike", "adidas", "puma", "reebok", "philips", "bosch", "whirlpool", "haier",
    "hp", "dell", "lenovo", "asus", "acer", "canon", "nikon", "boat", "jbl", "noise",
    "fire", "boltt", "mi", "tcl", "hisense", "panasonic", "motorola", "nothing",
    "bajaj", "prestige", "havells", "usha", "orient", "voltas", "godrej",
}


def _normalize(text: object) -> str:
    text = str(text or "").lower()
    text = re.sub(r"[^a-z0-9\s.]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _parse_price(value) -> Optional[float]:
    try:
        if isinstance(value, str):
            match = re.search(r"\d+(?:\.\d+)?", value.replace(",", ""))
            if not match:
                return None
            value = match.group(0)
        price = float(value)
        return price if price > 0 else None
    except (TypeError, ValueError):
        return None


def _extract_number_unit(text: str, patterns: list[str]) -> Optional[tuple[float, str]]:
    normalized = _normalize(text)
    for pattern in patterns:
        match = re.search(pattern, normalized)
        if match:
            try:
                return float(match.group(1)), match.group(2).lower()
            except (TypeError, ValueError):
                pass
    return None


def _screen_size(text: str) -> Optional[float]:
    normalized = _normalize(text)
    match = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:inch|inches|in)\b", normalized)
    return float(match.group(1)) if match else None


def _resolution(text: str) -> Optional[str]:
    normalized = _normalize(text)
    if re.search(r"\b8k\b", normalized):
        return "8k"
    if re.search(r"\b4k\b", normalized):
        return "4k"
    if re.search(r"\b2k\b", normalized):
        return "2k"
    if re.search(r"\b(1080p|full hd|fhd)\b", normalized):
        return "1080p"
    if re.search(r"\b(720p|hd)\b", normalized):
        return "720p"
    return None


def _display_technology(text: str) -> Optional[str]:
    normalized = _normalize(text)
    # Most specific first.
    for value in ("micro rgb", "mini led", "neo qled", "qled", "oled", "qned", "led", "lcd"):
        if value in normalized:
            return value
    return None


def _product_family(text: str, category: str = "other") -> str:
    """Return a canonical product family instead of the whole normalized sentence.

    This is the critical fix for generic products such as clothing.  Previously a
    target like "women cotton oversized t shirt ..." was compared to the exact
    normalized competitor sentence, so nearly every valid clothing listing was
    rejected.  Now both sides can resolve to families such as tshirt, laptop,
    smartphone, chair, skincare, snack, book, jewelry, etc.
    """
    normalized = _normalize(text)
    compact = normalized.replace(" ", "")
    category = str(category or "other").strip().lower()

    families = {
        "television": ["smart tv", "television", " tv", "qled", "oled", "qned", "mini led"],
        "smartphone": ["smartphone", "mobile phone", "iphone", "android phone", "phone"],
        "laptop": ["laptop", "notebook", "chromebook", "macbook"],
        "tablet": ["tablet", "ipad"],
        "headphones": ["headphones", "headset", "earbuds", "earphones", "airpods"],
        "smartwatch": ["smartwatch", "smart watch", "fitness watch"],
        "camera": ["camera", "dslr", "mirrorless", "camcorder"],
        "refrigerator": ["refrigerator", "fridge"],
        "washing_machine": ["washing machine", "washingmachine", "washer"],
        "air_conditioner": ["air conditioner", "airconditioner", "split ac", "ac"],
        "microwave": ["microwave", "microwave oven"],
        "mixer_grinder": ["mixer grinder", "mixer", "grinder"],
        "tshirt": ["t shirt", "t-shirt", "tshirt", "tee shirt", "tee"],
        "shirt": ["shirt", "shirts"],
        "jeans": ["jeans", "denim jeans"],
        "trousers": ["trousers", "pants", "chinos"],
        "dress": ["dress", "gown"],
        "saree": ["saree", "sari"],
        "kurta": ["kurta", "kurti"],
        "shoes": ["shoes", "shoe", "sneakers", "trainers", "footwear"],
        "bag": ["bag", "backpack", "handbag", "purse", "wallet"],
        "chair": ["chair", "stool", "recliner"],
        "table": ["table", "desk", "dining table"],
        "sofa": ["sofa", "couch", "sectional"],
        "bed": ["bed", "cot", "mattress"],
        "bottle": ["bottle", "flask", "thermos"],
        "snack": ["snack", "chips", "namkeen", "biscuit", "cookie", "chocolate", "candy"],
        "beverage": ["beverage", "drink", "juice", "coffee", "tea", "water", "soda", "energy drink"],
        "skincare": ["cream", "serum", "moisturizer", "lotion", "cleanser", "sunscreen", "face wash", "toner"],
        "makeup": ["lipstick", "foundation", "concealer", "mascara", "eyeliner", "blush", "makeup"],
        "shampoo": ["shampoo", "conditioner"],
        "fitness": ["dumbbell", "kettlebell", "treadmill", "yoga mat", "resistance band", "fitness", "gym"],
        "toy": ["toy", "doll", "puzzle", "lego", "action figure", "building blocks"],
        "game": ["game", "board game", "playing cards", "console game"],
        "book": ["book", "novel", "textbook", "comic", "magazine"],
        "jewelry": ["ring", "necklace", "earring", "bracelet", "bangle", "pendant", "jewelry", "jewellery"],
        "pet_food": ["dog food", "cat food", "pet food", "kibble", "pet treats"],
        "pet_accessory": ["pet collar", "leash", "pet bed", "pet bowl", "pet toy"],
        "stationery": ["pen", "pencil", "notebook", "diary", "marker", "stapler", "folder", "stationery"],
        "artwork": ["painting", "artwork", "art print", "poster", "sculpture", "drawing", "canvas"],
    }

    for family, terms in families.items():
        for term in terms:
            term_n = _normalize(term)
            if term_n in normalized or term_n.replace(" ", "") in compact:
                return family

    category_fallback = {
        "electronics": "electronic_device",
        "clothing_apparel": "apparel",
        "home_garden": "home_product",
        "food_beverage": "food_product",
        "beauty_personal_care": "beauty_product",
        "sports_outdoors": "sports_product",
        "toys_games": "toy_game",
        "books_media": "media_product",
        "handmade_crafts": "handmade_product",
        "jewelry_accessories": "fashion_accessory",
        "art_collectibles": "art_product",
        "pet_supplies": "pet_product",
        "health_wellness": "health_product",
        "office_supplies": "office_product",
        "other": "general_product",
    }
    return category_fallback.get(category, "general_product")


def _specifications(text: str) -> dict:
    normalized = _normalize(text)
    specs = {}
    size = _screen_size(normalized)
    if size is not None:
        specs["screen_size"] = size
    resolution = _resolution(normalized)
    if resolution:
        specs["resolution"] = resolution
    display = _display_technology(normalized)
    if display:
        specs["display_technology"] = display

    watt = re.search(r"\b(\d+(?:\.\d+)?)\s*w(?:att|atts)?\b", normalized)
    if watt:
        specs["wattage"] = float(watt.group(1))

    storage = re.search(r"\b(\d+(?:\.\d+)?)\s*(gb|tb)\b", normalized)
    if storage:
        amount = float(storage.group(1)) * (1024 if storage.group(2) == "tb" else 1)
        specs["storage_gb"] = amount

    ram = re.search(r"\b(\d+(?:\.\d+)?)\s*gb\s*ram\b", normalized)
    if ram:
        specs["ram_gb"] = float(ram.group(1))

    return specs


def _model_identifiers(text: str) -> set[str]:
    normalized = _normalize(text)
    candidates = set(re.findall(r"\b[a-z]{1,8}\d+[a-z0-9-]*\b", normalized))
    # Exclude common specification tokens such as 4k, 55inch-like fragments.
    candidates = {x for x in candidates if x not in {"4k", "8k", "2k", "1080p", "720p"}}
    return candidates


def _target_context(product_name: str, product_context: Optional[dict]) -> dict:
    context = dict(product_context) if isinstance(product_context, dict) else {}
    context.setdefault("corrected_name", product_name)
    context.setdefault("search_query", product_name)
    context.setdefault("product_type", product_name)
    context.setdefault("attributes", {})
    context.setdefault("brand", None)
    context.setdefault("model", None)
    context.setdefault("description", "")
    context.setdefault("is_generic", False)
    context.setdefault("category", "other")
    context["category"] = str(context.get("category") or "other").strip().lower()
    context.setdefault("match_mode", "comparable" if context.get("is_generic") else "exact")
    if context.get("is_generic"):
        context["match_mode"] = "comparable"
    return context


# -------------------------------------------------------
# Competitor Price Search
# -------------------------------------------------------

def get_mock_competitor_prices(
    product_name: str,
    category: str,
    description: Optional[str] = None,
) -> list:
    """Fetch live Google Shopping competitors and fall back to clearly-labelled mock data."""
    category = str(category or "other").strip().lower()
    if category not in VALID_CATEGORIES:
        category = "other"

    improved = improve_product_search(product_name, category, description)
    improved["description"] = str(description or "").strip()
    improved["category"] = category

    corrected_name = str(improved.get("corrected_name") or product_name or "Unknown Product").strip()
    search_query = str(improved.get("search_query") or corrected_name).strip()
    logger.info(f"Corrected Product: {corrected_name}")
    logger.info(f"Search Query: {search_query}")
    logger.info(f"Generic Product: {improved.get('is_generic', False)}")
    logger.info(f"Match Mode: {improved.get('match_mode')}")
    logger.info(f"Brand: {improved.get('brand')}")
    logger.info(f"Model: {improved.get('model')}")
    logger.info(f"Product Type: {improved.get('product_type')}")
    logger.info(f"Attributes: {improved.get('attributes', {})}")

    if SERP_API_KEY:
        try:
            query = f"{search_query} price India".strip()
            logger.info(f"Final Google Shopping Query: {query}")
            search = GoogleSearch({
                "engine": "google_shopping",
                "q": query,
                "location": "India",
                "hl": "en",
                "gl": "in",
                "num": 40,
                "api_key": SERP_API_KEY,
            })
            results = search.get_dict()
            shopping_results = results.get("shopping_results", [])
            if not isinstance(shopping_results, list):
                shopping_results = []
            logger.info(f"SerpAPI returned {len(shopping_results)} listings.")

            competitors = []
            for item in shopping_results:
                if not isinstance(item, dict):
                    continue
                price = _parse_price(item.get("price"))
                title = str(item.get("title") or "").strip()
                source = str(item.get("source") or item.get("merchant") or "Google Shopping").strip()
                if price is None or not title:
                    continue
                competitors.append({
                    "source_name": source or "Google Shopping",
                    "product_title": title,
                    "price": price,
                    "is_mock": False,
                })

            competitors = clean_competitor_prices(competitors, corrected_name)
            competitors = filter_similar_products(corrected_name, competitors, improved)
            competitors = filter_price_outliers(competitors)

            # Prefer a smaller set of genuinely relevant products over a larger noisy set.
            if len(competitors) >= 3:
                logger.info(f"Using {len(competitors)} verified similar live competitors.")
                return competitors

            logger.warning(f"Only {len(competitors)} reliable similar live competitor(s) remain; using mock fallback.")
        except Exception as exc:
            logger.exception(f"SerpAPI request failed: {exc}")
    else:
        logger.warning("SERPAPI_API_KEY unavailable. Using category-level mock competitor data.")

    fallback = []
    for source, title, base_price in MOCK_COMPETITORS.get(category, MOCK_COMPETITORS["other"]):
        fallback.append({
            "source_name": source,
            "product_title": title,
            "price": round(base_price * random.uniform(0.90, 1.10), 2),
            "is_mock": True,
        })
    fallback = clean_competitor_prices(fallback, corrected_name)
    logger.warning("Using category-level mock competitor data. These prices are illustrative only.")
    return fallback


# -------------------------------------------------------
# Competitor Data Cleaning
# -------------------------------------------------------

def clean_competitor_prices(competitors: list, product_name: str = "") -> list:
    """Remove invalid, duplicate and obvious accessory listings without doing statistical filtering."""
    cleaned = []
    seen = set()
    target_tokens = set(_normalize(product_name).split())
    target_is_accessory = bool(ACCESSORY_WORDS.intersection(target_tokens))

    for item in competitors or []:
        if not isinstance(item, dict):
            continue
        price = _parse_price(item.get("price"))
        title = str(item.get("product_title") or "").strip()
        source = str(item.get("source_name") or "Google Shopping").strip() or "Google Shopping"
        if price is None or not title:
            continue
        normalized_title = _normalize(title)
        if not normalized_title:
            continue
        key = (normalized_title, source.lower())
        if key in seen:
            continue
        seen.add(key)

        title_tokens = set(normalized_title.split())
        accessory_matches = ACCESSORY_WORDS.intersection(title_tokens)
        if accessory_matches and not target_is_accessory:
            logger.info(f"Rejected accessory listing: {title}")
            continue

        cleaned.append({**item, "source_name": source, "product_title": title, "price": price})

    cleaned.sort(key=lambda x: x["price"])
    logger.info(f"Competitor cleaning: {len(competitors or [])} -> {len(cleaned)}")
    return cleaned


# ============================================================
# Brand Evidence Helper
# ============================================================

def _brand_evidence(
    target_brand: Optional[str],
    competitor_title: str,
) -> tuple[bool, bool]:
    """
    Determine whether the competitor title supports or conflicts
    with the target brand.

    Returns:
        (brand_match, brand_conflict)

    brand_match:
        True when the target brand is explicitly found.

    brand_conflict:
        True when another known brand is explicitly found while
        the target brand is missing.

    Important:
        Unknown brand information is NOT treated as a conflict.
    """

    if not target_brand:
        return False, False

    target = _normalize(target_brand)

    if not target:
        return False, False

    normalized_title = _normalize(competitor_title)
    title_tokens = set(normalized_title.split())

    # Direct target-brand match.
    brand_match = target in title_tokens

    # Detect clearly known competing brands.
    competitor_brands = KNOWN_BRANDS.intersection(title_tokens)

    # Conflict only when another known brand is explicitly present.
    brand_conflict = bool(
        competitor_brands
        and target not in competitor_brands
    )

    return brand_match, brand_conflict


# ============================================================
# Similar Product Filter
# ============================================================

def filter_similar_products(
    product_name: str,
    competitors: list,
    product_context: Optional[dict] = None,
) -> list:
    """
    Universal category-aware competitor matching.

    Designed to work across:

        - Electronics
        - Clothing & Apparel
        - Home & Garden
        - Food & Beverage
        - Beauty & Personal Care
        - Sports & Outdoors
        - Toys & Games
        - Books & Media
        - Handmade & Crafts
        - Jewelry & Accessories
        - Art & Collectibles
        - Pet Supplies
        - Health & Wellness
        - Office Supplies
        - Other

    Matching strategy:

        1. Product family
        2. Product type
        3. Brand evidence
        4. Model identity
        5. Important specifications
        6. Explicit Gemini attributes
        7. Token overlap
        8. Fuzzy similarity
        9. Category-aware scoring
        10. Hard conflict rejection

    Important principle:

        Missing information = UNKNOWN

        It is NOT automatically treated as a mismatch.

    This is important because marketplace titles are often incomplete.
    """

    # --------------------------------------------------------
    # Empty input
    # --------------------------------------------------------

    if not competitors:
        logger.info("No competitors supplied for similarity filtering.")
        return []

    # --------------------------------------------------------
    # Build target context
    # --------------------------------------------------------

    context = _target_context(
        product_name,
        product_context,
    )

    category = _normalize(
        context.get("category", "other")
    )

    target_name = _normalize(
        context.get(
            "corrected_name",
            product_name,
        )
    )

    target_query = _normalize(
        context.get(
            "search_query",
            product_name,
        )
    )

    target_type = _normalize(
        context.get(
            "product_type",
            "",
        )
    )

    target_brand = _normalize(
        context.get(
            "brand",
            "",
        )
    )

    target_model = _normalize(
        context.get(
            "model",
            "",
        )
    )

    target_description = _normalize(
        context.get(
            "description",
            "",
        )
    )

    # --------------------------------------------------------
    # Combined target text
    # --------------------------------------------------------

    target_text = " ".join(
        part
        for part in [
            target_name,
            target_query,
            target_type,
            target_description,
        ]
        if part
    )

    # --------------------------------------------------------
    # Product family
    #
    # IMPORTANT:
    # Current _product_family() accepts ONE argument.
    # --------------------------------------------------------

    target_family = _product_family(
        target_text
    )

    # --------------------------------------------------------
    # Target specifications
    # --------------------------------------------------------

    target_specs = _specifications(
        target_text
    )

    # --------------------------------------------------------
    # Model identifiers
    # --------------------------------------------------------

    target_identity_text = " ".join(
        part
        for part in [
            target_model,
            target_name,
            target_query,
        ]
        if part
    )

    target_ids = _model_identifiers(
        target_identity_text
    )

    # --------------------------------------------------------
    # Gemini attributes
    # --------------------------------------------------------

    target_attrs = context.get(
        "attributes",
        {},
    )

    if not isinstance(target_attrs, dict):
        target_attrs = {}

    # --------------------------------------------------------
    # Tokens
    # --------------------------------------------------------

    target_tokens = _tokens(
        f"{target_name} {target_query}"
    )

    target_type_tokens = _tokens(
        target_type
    )

    # --------------------------------------------------------
    # Matching mode
    # --------------------------------------------------------

    is_generic = bool(
        context.get(
            "is_generic",
            False,
        )
    )

    match_mode = context.get(
        "match_mode",
        "comparable",
    )

    if match_mode not in {
        "exact",
        "comparable",
    }:
        match_mode = "comparable"

    # Generic products must never be treated as exact products.
    if is_generic:
        match_mode = "comparable"

    # --------------------------------------------------------
    # Exact identity
    #
    # Exact mode is only meaningful when we have real identity
    # information such as brand/model.
    # --------------------------------------------------------

    exact_identity = (
        match_mode == "exact"
        and bool(
            target_brand
            or target_model
            or target_ids
        )
    )

    logger.info(
        "========== SIMILARITY FILTER =========="
    )

    logger.info(
        "Target product      : %s",
        target_name,
    )

    logger.info(
        "Target category     : %s",
        category,
    )

    logger.info(
        "Target family       : %s",
        target_family,
    )

    logger.info(
        "Target type         : %s",
        target_type,
    )

    logger.info(
        "Target brand        : %s",
        target_brand or "unknown",
    )

    logger.info(
        "Target model        : %s",
        target_model or "unknown",
    )

    logger.info(
        "Target specifications: %s",
        target_specs,
    )

    logger.info(
        "Match mode          : %s",
        match_mode,
    )

    logger.info(
        "========================================"
    )

    # ========================================================
    # Scoring
    # ========================================================

    scored = []

    # ========================================================
    # Process every competitor
    # ========================================================

    for item in competitors:

        # ----------------------------------------------------
        # Validate item
        # ----------------------------------------------------

        if not isinstance(item, dict):
            continue

        title = str(
            item.get(
                "product_title",
                "",
            )
            or ""
        ).strip()

        if not title:
            continue

        normalized = _normalize(
            title
        )

        if not normalized:
            continue

        title_tokens = set(
            normalized.split()
        )

        # ====================================================
        # 1. Accessory rejection
        # ====================================================

        target_has_accessory_word = bool(
            ACCESSORY_WORDS.intersection(
                target_tokens
            )
        )

        competitor_has_accessory_word = bool(
            ACCESSORY_WORDS.intersection(
                title_tokens
            )
        )

        if (
            competitor_has_accessory_word
            and not target_has_accessory_word
        ):
            logger.info(
                "Rejected accessory listing: %s",
                title,
            )
            continue

        # ====================================================
        # 2. Competitor product family
        # ====================================================

        competitor_family = _product_family(
            normalized
        )

        # ----------------------------------------------------
        # Family mismatch
        #
        # We reject obvious family mismatches.
        #
        # Example:
        # Laptop vs laptop bag
        # Shampoo vs lipstick
        # Running shoes vs football
        #
        # But unknown/general families are allowed through
        # scoring.
        # ----------------------------------------------------

        family_match = (
            target_family == competitor_family
        )

        target_family_known = bool(
            target_family
            and target_family != target_text
        )

        competitor_family_known = bool(
            competitor_family
            and competitor_family != normalized
        )

        if (
            target_family_known
            and competitor_family_known
            and target_family != competitor_family
        ):
            logger.info(
                "Rejected family mismatch: %s | target=%s | competitor=%s",
                title,
                target_family,
                competitor_family,
            )
            continue

        # ====================================================
        # 3. Competitor specifications
        # ====================================================

        competitor_specs = _specifications(
            normalized
        )

        # ====================================================
        # 4. Competitor model identifiers
        # ====================================================

        competitor_ids = _model_identifiers(
            normalized
        )

        identifier_match = bool(
            target_ids.intersection(
                competitor_ids
            )
        )

        # ====================================================
        # 5. Brand evidence
        # ====================================================

        brand_match, brand_conflict = _brand_evidence(
            target_brand,
            title,
        )

        # ====================================================
        # 6. Exact product identity checks
        # ====================================================

        if exact_identity:

            # ------------------------------------------------
            # If a model exists, model identity is critical.
            # ------------------------------------------------

            if target_model or target_ids:

                if not identifier_match:

                    logger.info(
                        "Rejected exact-model mismatch: %s | target_ids=%s | competitor_ids=%s",
                        title,
                        target_ids,
                        competitor_ids,
                    )

                    continue

            # ------------------------------------------------
            # If target brand is known and competitor explicitly
            # shows another known brand, reject.
            # ------------------------------------------------

            if (
                target_brand
                and brand_conflict
            ):

                logger.info(
                    "Rejected exact-brand mismatch: %s | target_brand=%s",
                    title,
                    target_brand,
                )

                continue

        # ====================================================
        # 7. Important specification comparisons
        # ====================================================

        resolution_match = None

        if (
            target_specs.get("resolution")
            and competitor_specs.get("resolution")
        ):
            resolution_match = (
                target_specs["resolution"]
                == competitor_specs["resolution"]
            )

        display_match = None

        if (
            target_specs.get("display_technology")
            and competitor_specs.get(
                "display_technology"
            )
        ):
            display_match = (
                target_specs["display_technology"]
                == competitor_specs["display_technology"]
            )

        # ----------------------------------------------------
        # Screen size
        #
        # Current _specifications() uses "screen_size".
        # ----------------------------------------------------

        screen_match = None

        if (
            target_specs.get("screen_size")
            is not None
            and competitor_specs.get("screen_size")
            is not None
        ):

            screen_match = (
                abs(
                    target_specs["screen_size"]
                    - competitor_specs["screen_size"]
                )
                <= 0.5
            )

            # Screen size is a strong identity signal for
            # televisions, monitors and laptops.
            if screen_match is False:

                logger.info(
                    "Rejected screen-size mismatch: %s | target=%s | competitor=%s",
                    title,
                    target_specs["screen_size"],
                    competitor_specs["screen_size"],
                )

                continue

        # ====================================================
        # 8. Generic numeric specification matching
        # ====================================================

        spec_keys = {
            "screen_size",
            "storage_gb",
            "ram_gb",
            "wattage",
            "battery_mah",
            "pack_count",
            "quantity",
        }

        spec_matches = 0
        spec_conflicts = 0
        spec_available = 0

        for key in spec_keys:

            target_value = target_specs.get(
                key
            )

            competitor_value = competitor_specs.get(
                key
            )

            # ------------------------------------------------
            # Missing information is UNKNOWN.
            # ------------------------------------------------

            if (
                target_value is None
                or competitor_value is None
            ):
                continue

            spec_available += 1

            # ------------------------------------------------
            # Numeric comparison
            # ------------------------------------------------

            try:

                tolerance = 0.5

                # Small relative tolerance for larger values.
                if isinstance(
                    target_value,
                    (int, float),
                ):
                    tolerance = max(
                        0.5,
                        abs(
                            float(target_value)
                        ) * 0.03,
                    )

                same = (
                    abs(
                        float(target_value)
                        - float(competitor_value)
                    )
                    <= tolerance
                )

            except (
                TypeError,
                ValueError,
            ):

                same = (
                    _normalize(target_value)
                    == _normalize(competitor_value)
                )

            if same:
                spec_matches += 1
            else:
                spec_conflicts += 1

        # ----------------------------------------------------
        # Resolution
        # ----------------------------------------------------

        if resolution_match is True:
            spec_matches += 1
            spec_available += 1

        elif resolution_match is False:
            spec_conflicts += 1
            spec_available += 1

        # ----------------------------------------------------
        # Display technology
        # ----------------------------------------------------

        if display_match is True:
            spec_matches += 1
            spec_available += 1

        elif display_match is False:
            spec_conflicts += 1
            spec_available += 1

        # ----------------------------------------------------
        # Specification ratio
        # ----------------------------------------------------

        if spec_available:
            spec_ratio = (
                spec_matches
                / spec_available
            )
        else:
            # Unknown specifications should not punish
            # otherwise good products.
            spec_ratio = 0.50

        # ====================================================
        # 9. Explicit Gemini attribute matching
        # ====================================================

        attribute_matches = 0
        attribute_conflicts = 0

        numeric_attribute_keys = {
            "screen_size",
            "capacity",
            "volume",
            "weight",
            "storage",
            "storage_gb",
            "memory",
            "ram",
            "ram_gb",
            "wattage",
            "battery",
            "battery_mah",
            "quantity",
            "pack_count",
            "size",
        }

        for key, value in target_attrs.items():

            if value is None:
                continue

            key_n = _normalize(
                key
            )

            value_n = _normalize(
                value
            )

            if (
                not key_n
                or not value_n
            ):
                continue

            # ------------------------------------------------
            # Direct textual match
            # ------------------------------------------------

            if value_n in normalized:

                attribute_matches += 1
                continue

            # ------------------------------------------------
            # Numeric attribute
            # ------------------------------------------------

            if key_n in numeric_attribute_keys:

                target_match = re.search(
                    r"\d+(?:\.\d+)?",
                    value_n,
                )

                competitor_numbers = [
                    float(number)
                    for number in re.findall(
                        r"\d+(?:\.\d+)?",
                        normalized,
                    )
                ]

                if target_match:

                    target_number = float(
                        target_match.group(0)
                    )

                    tolerance = max(
                        0.5,
                        abs(target_number) * 0.03,
                    )

                    matched = any(
                        abs(
                            number
                            - target_number
                        )
                        <= tolerance
                        for number in competitor_numbers
                    )

                    if matched:
                        attribute_matches += 1
                    else:
                        attribute_conflicts += 1

                continue

            # ------------------------------------------------
            # Known specification attributes
            # ------------------------------------------------

            if (
                key_n == "resolution"
                and resolution_match is False
            ):
                attribute_conflicts += 1
                continue

            if (
                key_n == "display_technology"
                and display_match is False
            ):
                attribute_conflicts += 1
                continue

            # ------------------------------------------------
            # Generic textual attribute.
            #
            # Only treat it as a conflict if competitor title
            # explicitly contains another value.
            #
            # Missing title information remains UNKNOWN.
            # ------------------------------------------------

            attribute_tokens = set(
                value_n.split()
            )

            if (
                attribute_tokens
                and attribute_tokens.intersection(
                    title_tokens
                )
            ):
                attribute_matches += 1

        # ====================================================
        # 10. Token overlap
        # ====================================================

        target_name_tokens = _tokens(
            target_name
        )

        target_query_tokens = _tokens(
            target_query
        )

        combined_target_tokens = (
            target_name_tokens
            | target_query_tokens
        )

        if combined_target_tokens:

            overlap = (
                len(
                    combined_target_tokens
                    .intersection(
                        title_tokens
                    )
                )
                / len(
                    combined_target_tokens
                )
            )

        else:
            overlap = 0.0

        # ====================================================
        # 11. Product type overlap
        # ====================================================

        if target_type_tokens:

            type_overlap = (
                len(
                    target_type_tokens
                    .intersection(
                        title_tokens
                    )
                )
                / len(
                    target_type_tokens
                )
            )

        else:

            type_overlap = 0.0

        # ====================================================
        # 12. Fuzzy similarity
        # ====================================================

        fuzzy = max(
            fuzz.token_set_ratio(
                target_name,
                normalized,
            ),
            fuzz.token_sort_ratio(
                target_name,
                normalized,
            ),
        ) / 100.0

        # ====================================================
        # 13. Strong identity signals
        # ====================================================

        identity_score = 0.0

        if identifier_match:
            identity_score += 15.0

        if brand_match:
            identity_score += 8.0

        if family_match:
            identity_score += 12.0

        # ====================================================
        # 14. Category-aware scoring
        # ====================================================

        #
        # Different categories need different priorities.
        #
        # Electronics:
        #   model/specification is extremely important.
        #
        # Clothing:
        #   type/category/attributes matter more than model.
        #
        # Food:
        #   product type, pack/quantity and brand matter.
        #
        # Beauty:
        #   formulation/product type and brand matter.
        #
        # Books:
        #   title/author/ISBN-like identity matters.
        #
        # Handmade/art:
        #   exact model usually does not exist, therefore
        #   comparable matching is more appropriate.
        #

        if category == "electronics":

            score = (
                type_overlap * 20
                + overlap * 18
                + fuzzy * 12
                + spec_ratio * 22
                + identity_score
                + attribute_matches * 3
            )

        elif category == "clothing_apparel":

            score = (
                type_overlap * 25
                + overlap * 20
                + fuzzy * 18
                + spec_ratio * 10
                + identity_score
                + attribute_matches * 4
            )

        elif category == "home_garden":

            score = (
                type_overlap * 24
                + overlap * 20
                + fuzzy * 16
                + spec_ratio * 16
                + identity_score
                + attribute_matches * 3
            )

        elif category == "food_beverage":

            score = (
                type_overlap * 26
                + overlap * 20
                + fuzzy * 15
                + spec_ratio * 16
                + identity_score
                + attribute_matches * 4
            )

        elif category == "beauty_personal_care":

            score = (
                type_overlap * 27
                + overlap * 20
                + fuzzy * 16
                + spec_ratio * 12
                + identity_score
                + attribute_matches * 4
            )

        elif category == "sports_outdoors":

            score = (
                type_overlap * 25
                + overlap * 20
                + fuzzy * 16
                + spec_ratio * 15
                + identity_score
                + attribute_matches * 4
            )

        elif category == "toys_games":

            score = (
                type_overlap * 25
                + overlap * 20
                + fuzzy * 18
                + spec_ratio * 12
                + identity_score
                + attribute_matches * 4
            )

        elif category == "books_media":

            score = (
                type_overlap * 20
                + overlap * 28
                + fuzzy * 22
                + spec_ratio * 8
                + identity_score
                + attribute_matches * 3
            )

        elif category == "handmade_crafts":

            score = (
                type_overlap * 25
                + overlap * 20
                + fuzzy * 20
                + spec_ratio * 10
                + identity_score
                + attribute_matches * 5
            )

        elif category == "jewelry_accessories":

            score = (
                type_overlap * 25
                + overlap * 20
                + fuzzy * 18
                + spec_ratio * 12
                + identity_score
                + attribute_matches * 4
            )

        elif category == "art_collectibles":

            score = (
                type_overlap * 22
                + overlap * 22
                + fuzzy * 22
                + spec_ratio * 8
                + identity_score
                + attribute_matches * 5
            )

        elif category == "pet_supplies":

            score = (
                type_overlap * 26
                + overlap * 20
                + fuzzy * 17
                + spec_ratio * 14
                + identity_score
                + attribute_matches * 4
            )

        elif category == "health_wellness":

            score = (
                type_overlap * 28
                + overlap * 20
                + fuzzy * 17
                + spec_ratio * 14
                + identity_score
                + attribute_matches * 4
            )

        elif category == "office_supplies":

            score = (
                type_overlap * 27
                + overlap * 20
                + fuzzy * 18
                + spec_ratio * 12
                + identity_score
                + attribute_matches * 4
            )

        else:

            score = (
                type_overlap * 22
                + overlap * 22
                + fuzzy * 20
                + spec_ratio * 12
                + identity_score
                + attribute_matches * 4
            )

        # ====================================================
        # 15. Generic product bonus
        # ====================================================

        #
        # For products without a known model, family/type
        # similarity is more important.
        #

        if is_generic:

            if family_match:
                score += 8.0

            if type_overlap >= 0.50:
                score += 5.0

        # ====================================================
        # 16. Brand handling
        # ====================================================

        if brand_match:

            score += 5.0

        if brand_conflict:

            #
            # Brand conflict is serious for branded products.
            # But it is NOT always a hard rejection because
            # comparable products can legitimately be from
            # another brand.
            #

            if exact_identity:

                score -= 20.0

            else:

                score -= 10.0

        # ====================================================
        # 17. Specification conflict penalty
        # ====================================================

        score -= min(
            spec_conflicts * 8.0,
            30.0,
        )

        # ====================================================
        # 18. Attribute conflict penalty
        # ====================================================

        score -= min(
            attribute_conflicts * 7.0,
            28.0,
        )

        # ====================================================
        # 19. Resolution conflict
        # ====================================================

        if resolution_match is False:

            score -= 10.0

        # ====================================================
        # 20. Display technology conflict
        # ====================================================

        if display_match is False:

            score -= 8.0

        # ====================================================
        # 21. Clamp score
        # ====================================================

        score = max(
            0.0,
            min(
                100.0,
                score,
            ),
        )

        # ====================================================
        # 22. Determine threshold
        # ====================================================

        if match_mode == "exact":

            threshold = 65.0

        else:

            threshold = 48.0

        # ----------------------------------------------------
        # Strong evidence lowers required threshold.
        # ----------------------------------------------------

        if family_match:

            threshold -= 7.0

        if brand_match:

            threshold -= 4.0

        if identifier_match:

            threshold -= 10.0

        if attribute_matches >= 2:

            threshold -= 3.0

        # Do not let threshold become too permissive.
        threshold = max(
            35.0,
            threshold,
        )

        # ====================================================
        # 23. Minimum structural similarity
        # ====================================================

        structural_match = (
            family_match
            or type_overlap >= 0.25
            or overlap >= 0.30
        )

        # ====================================================
        # 24. Final similarity decision
        # ====================================================

        is_similar = (
            score >= threshold
            and structural_match
            and attribute_conflicts < 3
            and spec_conflicts < 4
        )

        # ----------------------------------------------------
        # Exact mode additional protection
        # ----------------------------------------------------

        if match_mode == "exact":

            if target_model:

                if not identifier_match:

                    is_similar = False

            if target_brand:

                if brand_conflict:

                    is_similar = False

        # ====================================================
        # 25. Additional protection for obvious conflicts
        # ====================================================

        #
        # If target has a very specific product family,
        # do not accept a competitor merely because fuzzy
        # text similarity is high.
        #

        if (
            target_family_known
            and competitor_family_known
            and not family_match
        ):

            is_similar = False

        # ====================================================
        # 26. Match quality
        # ====================================================

        if score >= 80:

            match_quality = "strong"

        elif score >= 65:

            match_quality = "moderate"

        else:

            match_quality = "weak"

        # ====================================================
        # 27. Logging
        # ====================================================

        logger.info(
            "Similarity: %s | "
            "category=%s | "
            "family=%s/%s | "
            "score=%.1f | "
            "threshold=%.1f | "
            "type=%.2f | "
            "overlap=%.2f | "
            "fuzzy=%.1f | "
            "brand_match=%s | "
            "brand_conflict=%s | "
            "model_match=%s | "
            "spec_ratio=%.2f | "
            "spec_conflicts=%d | "
            "attribute_matches=%d | "
            "attribute_conflicts=%d | "
            "similar=%s",
            title,
            category,
            target_family,
            competitor_family,
            score,
            threshold,
            type_overlap,
            overlap,
            fuzzy * 100,
            brand_match,
            brand_conflict,
            identifier_match,
            spec_ratio,
            spec_conflicts,
            attribute_matches,
            attribute_conflicts,
            is_similar,
        )

        # ====================================================
        # 28. Store accepted competitor
        # ====================================================

        if is_similar:

            scored.append(
                {
                    **item,
                    "_similarity_score": round(
                        score,
                        2,
                    ),
                    "_match_quality": match_quality,
                    "_family_match": family_match,
                    "_brand_match": brand_match,
                    "_brand_conflict": brand_conflict,
                    "_model_match": identifier_match,
                    "_spec_ratio": round(
                        spec_ratio,
                        3,
                    ),
                }
            )

    # ========================================================
    # Sort strongest matches first
    # ========================================================

    scored.sort(
        key=lambda x: x.get(
            "_similarity_score",
            0,
        ),
        reverse=True,
    )

    logger.info(
        "Final similar products: %d / %d",
        len(scored),
        len(competitors),
    )

    return scored


# -------------------------------------------------------
# Price Outlier Filter
# -------------------------------------------------------

def filter_price_outliers(competitors: list) -> list:
    """Remove extreme prices only after product similarity has already been established."""
    valid = []
    for item in competitors or []:
        if not isinstance(item, dict):
            continue
        price = _parse_price(item.get("price"))
        if price is None:
            continue
        valid.append({**item, "price": price})

    if len(valid) < 5:
        return valid

    prices = [x["price"] for x in valid]
    median = statistics.median(prices)
    q1, q3 = statistics.quantiles(prices, n=4, method="inclusive")[0], statistics.quantiles(prices, n=4, method="inclusive")[2]
    iqr = q3 - q1
    if iqr > 0:
        lower = max(q1 - 1.5 * iqr, median * 0.35)
        upper = min(q3 + 1.5 * iqr, median * 3.0)
    else:
        lower, upper = median * 0.50, median * 1.50

    filtered = [x for x in valid if lower <= x["price"] <= upper]
    if not filtered:
        return valid
    logger.info(f"Outlier filtering: {len(valid)} -> {len(filtered)} | median=₹{median:.2f} | range=₹{lower:.2f}-₹{upper:.2f}")
    return filtered


# -------------------------------------------------------
# Market Summary
# -------------------------------------------------------

def generate_market_summary(competitor_prices: list) -> dict:
    """Calculate market statistics and evidence quality without treating mock data as live evidence."""
    valid = []
    for item in competitor_prices or []:
        if not isinstance(item, dict):
            continue
        price = _parse_price(item.get("price"))
        if price is None:
            continue
        valid.append({**item, "price": price})
    if not valid:
        return {}

    live = [x for x in valid if not x.get("is_mock", False)]
    mock = [x for x in valid if x.get("is_mock", False)]
    live_prices = [x["price"] for x in live]
    all_prices = [x["price"] for x in valid]
    anchor_prices = live_prices if live_prices else [x["price"] for x in mock]
    median = statistics.median(anchor_prices)
    spread = (max(anchor_prices) - min(anchor_prices)) / max(median, 1)
    sources = {str(x.get("source_name", "")).strip().lower() for x in live if x.get("source_name")}
    quality = "strong" if len(live) >= 8 else "good" if len(live) >= 5 else "limited" if len(live) >= 3 else "very_limited" if live else "mock_only"
    consistency = "very_high" if spread <= 0.20 else "high" if spread <= 0.40 else "moderate" if spread <= 0.75 else "low"
    similarity_scores = [float(x.get("_similarity_score", 0)) for x in live if x.get("_similarity_score") is not None]
    avg_similarity = statistics.mean(similarity_scores) if similarity_scores else None

    return {
        "average_price": round(statistics.mean(anchor_prices), 2),
        "median_price": round(median, 2),
        "lowest_price": round(min(anchor_prices), 2),
        "highest_price": round(max(anchor_prices), 2),
        "competitor_count": len(valid),
        "live_competitors": len(live),
        "mock_competitors": len(mock),
        "price_spread": round(spread, 2),
        "market_competitiveness": "Very High" if spread < 0.20 else "High" if spread < 0.40 else "Medium" if spread < 0.70 else "Low",
        "market_data_quality": quality,
        "price_consistency": consistency,
        "source_diversity": len(sources),
        "average_similarity_score": round(avg_similarity, 1) if avg_similarity is not None else None,
        "anchor_type": "live" if live else "mock",
    }


# -------------------------------------------------------
# Confidence Scoring
# -------------------------------------------------------

def calculate_confidence_score(competitor_prices: list, pricing_score: int, ai_confidence: str = "unavailable") -> tuple[int, str]:
    """Deterministic 0-100 confidence based on live evidence, relevance, consistency and source diversity."""
    live=[x for x in competitor_prices or [] if isinstance(x,dict) and not x.get("is_mock",False) and _parse_price(x.get("price")) is not None]
    mock=[x for x in competitor_prices or [] if isinstance(x,dict) and x.get("is_mock",False) and _parse_price(x.get("price")) is not None]
    if not live:
        score=15 if mock else 5
        logger.info(f"Confidence score: {score} | no live evidence")
        return score,"low"
    prices=[_parse_price(x.get("price")) for x in live]
    prices=[p for p in prices if p is not None]
    median=statistics.median(prices)
    spread=(max(prices)-min(prices))/max(median,1)
    sources={str(x.get("source_name","")).strip().lower() for x in live if x.get("source_name")}
    sims=[float(x.get("_similarity_score",0)) for x in live if x.get("_similarity_score") is not None]
    avg_sim=statistics.mean(sims) if sims else 50.0
    strong=sum(1 for x in live if x.get("_match_quality") in {"exact","strong"})
    exact=sum(1 for x in live if x.get("_match_quality")=="exact" or x.get("_identifier_match") is True)
    weak=sum(1 for x in live if x.get("_match_quality")=="weak")

    count=min(len(live)/8.0,1.0)*25
    consistency=(20 if spread<=.20 else 17 if spread<=.40 else 14 if spread<=.60 else 10 if spread<=.80 else 7 if spread<=1.00 else 4 if spread<=1.25 else 1)
    relevance=max(0.0,min(25.0,(avg_sim-40.0)/60.0*25.0))
    strong_ratio=strong/len(live)
    exact_ratio=exact/len(live)
    match_points=min(strong_ratio,1.0)*10+min(exact_ratio,1.0)*5
    source_points=min(len(sources),5)/5.0*10
    pricing_points=max(0.0,min(5.0,float(pricing_score or 0)/20.0))
    score=int(round(count+consistency+relevance+match_points+source_points+pricing_points))
    score=max(0,min(100,score))

    if len(live)<3: score=min(score,39)
    elif len(live)<5: score=min(score,54)
    if spread>1.25: score=min(score,59)
    elif spread>1.00: score=min(score,69)
    if avg_sim<55: score=min(score,64)
    if strong_ratio<.25: score=min(score,69)
    if weak>len(live)/2: score=min(score,59)

    label="high" if score>=80 else "medium" if score>=55 else "low"
    logger.info(f"Confidence components: live={len(live)}, spread={spread:.2f}, sources={len(sources)}, similarity={avg_sim:.1f}, strong={strong}, exact={exact}, weak={weak}, pricing_score={pricing_score}, ai={ai_confidence}")
    logger.info(f"Confidence score: {score}")
    logger.info(f"Final confidence: {label}")
    return score,label



# -------------------------------------------------------
# Smart Pricing Fallback
# -------------------------------------------------------

def _smart_fallback(competitor_prices: list, cost_price: Optional[float] = None, product_name: str = "") -> dict:
    """Deterministic pricing fallback for Gemini quota/rate-limit/failure cases."""
    valid=[]
    for item in competitor_prices or []:
        if not isinstance(item,dict): continue
        price=_parse_price(item.get("price"))
        if price is not None: valid.append({**item,"price":price})
    if not valid:
        valid=[{"source_name":"Fallback","product_title":product_name or "Unknown product","price":999.0,"is_mock":True}]
    live=[x for x in valid if not x.get("is_mock",False)]
    anchor=live if live else valid
    prices=[x["price"] for x in anchor]
    median=statistics.median(prices); minimum=min(prices); maximum=max(prices)
    spread=(maximum-minimum)/max(median,1)
    multiplier=1.02 if spread<=.30 else 1.01 if spread<=.60 else 1.00
    recommended=median*multiplier
    cost=_parse_price(cost_price)
    if cost: recommended=max(recommended,cost/.90)
    if live:
        recommended=min(max(recommended,median*.90),median*1.15)
        if cost: recommended=max(recommended,cost/.90)
    recommended=round(recommended,2)
    floor=recommended*.90; ceiling=recommended*1.15
    if live:
        floor=max(floor,minimum*.90); ceiling=min(max(ceiling,recommended),maximum*1.15)
    if cost: floor=max(floor,cost/.95); ceiling=max(ceiling,floor,recommended)
    floor=round(min(floor,recommended),2); ceiling=round(max(ceiling,recommended),2)
    position="budget" if recommended<median*.95 else "premium" if recommended>median*1.05 else "mid_market"
    pricing_score=70 if len(live)>=8 else 58 if len(live)>=5 else 42 if len(live)>=3 else 20
    confidence_score,confidence=calculate_confidence_score(valid,pricing_score,"unavailable")
    quality="strong" if len(live)>=8 else "good" if len(live)>=5 else "limited" if len(live)>=3 else "very_limited" if live else "mock_only"
    margin=round((recommended-cost)/recommended*100,1) if cost and recommended>0 else None
    rationale=(f"Gemini pricing explanation was unavailable, so ₹{recommended:,.2f} was calculated from {len(live)} live competitor listings using the market median. The observed market spread is {spread:.2f}, and confidence is {confidence} based on market evidence quality." if live else f"Gemini pricing explanation was unavailable and no reliable live competitors were found. The recommendation of ₹{recommended:,.2f} is based on illustrative fallback data and should be validated.")
    return {"recommended_price":recommended,"price_floor":floor,"price_ceiling":ceiling,"market_position":position,"confidence":confidence,"confidence_score":confidence_score,"rationale":rationale,"pricing_score":pricing_score,"corrected_product_name":"","search_query":"","is_generic_product":False,"competitor_count":len(valid),"live_competitors":len(live),"mock_competitors":len(valid)-len(live),"market_spread":round(spread,2),"market_data_quality":quality,"ai_confidence":"unavailable","ai_used":False,"implied_margin_pct":margin}



# -------------------------------------------------------
# AI Pricing Recommendation
# -------------------------------------------------------

def generate_pricing_recommendation(
    product_name: str,
    category: str,
    description: Optional[str],
    competitor_prices: list,
    cost_price: Optional[float] = None,
) -> dict:
    """Generate a pricing recommendation with a deterministic evidence-based fallback.

    Gemini may provide an initial price and explanation, but final confidence is always
    calculated from structured market evidence rather than trusting Gemini's confidence label.
    """
    valid = []
    for item in competitor_prices or []:
        if not isinstance(item, dict):
            continue
        price = _parse_price(item.get("price"))
        if price is None:
            continue
        valid.append({**item, "price": price})

    if not valid:
        return _smart_fallback([], cost_price, product_name)

    summary = generate_market_summary(valid)
    if not summary:
        return _smart_fallback(valid, cost_price, product_name)

    live = [x for x in valid if not x.get("is_mock", False)]
    live_prices = [x["price"] for x in live]
    anchor_prices = live_prices if live_prices else [x["price"] for x in valid]
    median = statistics.median(anchor_prices)
    minimum = min(anchor_prices)
    maximum = max(anchor_prices)
    spread = (maximum - minimum) / max(median, 1)
    live_count = len(live)
    mock_count = len(valid) - live_count

    valid_cost = _parse_price(cost_price)
    market_data_quality = summary.get("market_data_quality", "unknown")

    # Try Gemini, but never let a quota/rate-limit failure break pricing.
    ai_confidence = "unavailable"
    ai_used = False
    ai_recommended = None
    ai_floor = None
    ai_ceiling = None
    ai_position = "mid_market"
    rationale = ""

    if client is not None:
        competitor_lines = []
        # Limit prompt size; market statistics, not every listing, are the important evidence.
        for competitor in valid[:15]:
            data_type = "mock" if competitor.get("is_mock", False) else "live"
            competitor_lines.append(
                f"- {competitor.get('source_name', 'Unknown')}: ₹{competitor['price']:.2f} | {competitor.get('product_title', product_name)} | {data_type}"
            )

        cost_text = f"₹{valid_cost:.2f}" if valid_cost else "unknown"
        prompt = f"""
You are an ecommerce pricing consultant for India.

PRODUCT: {product_name}
CATEGORY: {category}
DESCRIPTION: {description or 'Not provided'}
MANUFACTURING COST: {cost_text}

MARKET STATISTICS:
Median: ₹{median:.2f}
Minimum: ₹{minimum:.2f}
Maximum: ₹{maximum:.2f}
Spread: {spread:.2f}
Live listings: {live_count}
Mock listings: {mock_count}
Data quality: {market_data_quality}

LISTINGS:
{chr(10).join(competitor_lines)}

RULES:
- Live listings are stronger evidence than mock listings.
- Never use mock-only data as high-confidence evidence.
- Never recommend below manufacturing cost.
- Prefer the median of relevant live listings when live evidence exists.
- A wide spread lowers confidence.
- Do not treat different screen sizes or obviously different variants as exact matches.
- Return ONLY valid JSON.

JSON:
{{
  "recommended_price": number,
  "price_floor": number,
  "price_ceiling": number,
  "market_position": "budget|mid_market|premium",
  "confidence": "low|medium|high",
  "rationale": "3 concise sentences"
}}
"""
        try:
            logger.info("Calling Gemini for pricing recommendation.")
            response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
            content = (response.text or "").strip()
            if content.startswith("```"):
                content = re.sub(r"^```(?:json)?\s*", "", content, flags=re.I)
                content = re.sub(r"\s*```$", "", content)
            result = json.loads(content)
            ai_recommended = _parse_price(result.get("recommended_price"))
            ai_floor = _parse_price(result.get("price_floor"))
            ai_ceiling = _parse_price(result.get("price_ceiling"))
            ai_position = result.get("market_position", "mid_market")
            if ai_position not in {"budget", "mid_market", "premium"}:
                ai_position = "mid_market"
            ai_confidence = result.get("confidence", "low")
            if ai_confidence not in {"low", "medium", "high"}:
                ai_confidence = "low"
            rationale = str(result.get("rationale") or "").strip()
            if ai_recommended and ai_floor and ai_ceiling:
                ai_used = True
                logger.info(f"Gemini pricing response accepted: ₹{ai_recommended:.2f}")
        except Exception as exc:
            # 429 is expected on free-tier quota exhaustion; fallback immediately.
            logger.warning(f"Gemini pricing unavailable ({type(exc).__name__}): {exc}")
            logger.info("Continuing with deterministic market pricing fallback.")

    # Pricing anchor: live median first, then mock median only when live evidence is absent.
    recommended = ai_recommended if ai_used else median
    if live_count:
        # Protect against an AI number drifting too far from the observed live market.
        recommended = max(recommended, median * 0.90)
        recommended = min(recommended, median * 1.15)
    else:
        # Mock-only evidence is never allowed to look like a reliable market price.
        recommended = median

    # Cost protection: target at least 10% gross margin when cost is known.
    if valid_cost:
        recommended = max(recommended, valid_cost / 0.90)

    # If AI suggested a floor/ceiling, use them only as a secondary range signal.
    if live_count:
        floor = min(recommended, ai_floor) if ai_used and ai_floor else recommended * 0.90
        ceiling = max(recommended, ai_ceiling) if ai_used and ai_ceiling else recommended * 1.15
        # Keep the range commercially sensible around the observed market.
        floor = max(floor, median * 0.90)
        ceiling = min(ceiling, median * 1.25)
    else:
        floor = recommended * 0.90
        ceiling = recommended * 1.15

    if valid_cost:
        floor = max(floor, valid_cost / 0.95)
        ceiling = max(ceiling, floor)

    recommended = round(recommended, 2)
    floor = round(min(floor, recommended), 2)
    ceiling = round(max(ceiling, recommended), 2)

    if recommended < median * 0.95:
        position = "budget"
    elif recommended > median * 1.05:
        position = "premium"
    else:
        position = "mid_market"

    # Evidence pricing score. Independent of Gemini availability.
    similarity_scores = [float(x.get("_similarity_score", 0)) for x in live if x.get("_similarity_score") is not None]
    avg_similarity = statistics.mean(similarity_scores) if similarity_scores else 0.0
    strong_matches = sum(1 for x in live if x.get("_match_quality") in {"exact", "strong"})
    pricing_score = 100 if live_count >= 10 else 92 if live_count >= 8 else 82 if live_count >= 5 else 68 if live_count >= 3 else 40 if live_count else 15
    if avg_similarity >= 85: pricing_score += 5
    elif avg_similarity < 60: pricing_score -= 15
    elif avg_similarity < 70: pricing_score -= 8
    if spread > 1.00: pricing_score -= 20
    elif spread > 0.80: pricing_score -= 15
    elif spread > 0.60: pricing_score -= 10
    elif spread > 0.40: pricing_score -= 5
    if live_count and strong_matches == 0: pricing_score -= 10
    pricing_score = max(0, min(100, pricing_score))
    confidence_score, confidence = calculate_confidence_score(valid, pricing_score, ai_confidence)

    if not rationale or not ai_used:
        if live_count:
            rationale = (
                f"The recommended price of ₹{recommended:,.2f} is anchored to the median of {live_count} relevant live listings. "
                f"The observed market spread is {spread:.2f}, so the recommendation is positioned as {position.replace('_', ' ')}. "
                f"Confidence is {confidence} based on live-market coverage, price consistency, and competitor relevance."
            )
        else:
            rationale = (
                f"Only illustrative fallback competitor data was available, so ₹{recommended:,.2f} is a provisional reference rather than a reliable live-market price. "
                f"Confidence is low because no live competitor evidence was available."
            )

    implied_margin = None
    if valid_cost and recommended > 0:
        implied_margin = round((recommended - valid_cost) / recommended * 100, 1)

    final_result = {
        "recommended_price": recommended,
        "price_floor": floor,
        "price_ceiling": ceiling,
        "market_position": position,
        "confidence": confidence,
        "confidence_score": confidence_score,
        "rationale": rationale,
        "pricing_score": pricing_score,
        "corrected_product_name": "",
        "search_query": "",
        "is_generic_product": False,
        "competitor_count": len(valid),
        "live_competitors": live_count,
        "mock_competitors": mock_count,
        "market_spread": round(spread, 2),
        "market_data_quality": market_data_quality,
        "ai_confidence": ai_confidence,
        "ai_used": ai_used,
    }
    if implied_margin is not None:
        final_result["implied_margin_pct"] = implied_margin

    logger.info("========== FINAL PRICING ==========")
    logger.info(f"Product           : {product_name}")
    logger.info(f"Recommended price : ₹{recommended:.2f}")
    logger.info(f"Price floor       : ₹{floor:.2f}")
    logger.info(f"Price ceiling     : ₹{ceiling:.2f}")
    logger.info(f"Market position   : {position}")
    logger.info(f"Live competitors  : {live_count}")
    logger.info(f"Mock competitors  : {mock_count}")
    logger.info(f"Market spread     : {spread:.2f}")
    logger.info(f"Pricing score     : {pricing_score}")
    logger.info(f"AI used           : {ai_used}")
    logger.info(f"AI confidence     : {ai_confidence}")
    logger.info(f"Confidence score  : {confidence_score}")
    logger.info(f"Final confidence  : {confidence}")
    logger.info("====================================")
    return final_result