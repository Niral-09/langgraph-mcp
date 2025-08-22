"""AI-powered attribute extraction service."""

import re
import json
from typing import List, Dict, Any, Optional, Tuple
from langchain.llms import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage
from langchain.output_parsers import PydanticOutputParser
from bs4 import BeautifulSoup

from .models import ProductData, ExtractedAttribute, PriceInfo, Currency, AvailabilityStatus, ProductCategory
from .processors import TextProcessor, PriceProcessor
from ..utils.config import config
from ..monitoring.logger import Logger


class AttributeExtractor:
    """AI-powered product attribute extraction service."""
    
    def __init__(self):
        self.logger = Logger()
        self.text_processor = TextProcessor()
        self.price_processor = PriceProcessor()
        
        # Initialize LLM
        self.llm = self._initialize_llm()
        
        # Dutch language patterns
        self.dutch_patterns = {
            'price_indicators': ['prijs', 'bedrag', 'kosten', 'tarief'],
            'availability_indicators': {
                'in_stock': ['op voorraad', 'beschikbaar', 'leverbaar', 'direct leverbaar'],
                'out_of_stock': ['niet op voorraad', 'uitverkocht', 'niet leverbaar'],
                'limited': ['beperkt op voorraad', 'laatste stuks', 'bijna uitverkocht']
            },
            'brand_indicators': ['merk', 'fabrikant', 'brand'],
            'model_indicators': ['model', 'type', 'serie'],
            'sku_indicators': ['artikelnummer', 'productnummer', 'sku', 'code']
        }
    
    def _initialize_llm(self) -> Any:
        """Initialize the language model."""
        try:
            if config.openai_api_key:
                return ChatOpenAI(
                    openai_api_key=config.openai_api_key,
                    model_name=config.openai_model,
                    temperature=0.1
                )
            elif config.local_llm_enabled:
                # Initialize local LLM (Ollama)
                from langchain.llms import Ollama
                return Ollama(
                    base_url=config.ollama_host,
                    model=config.local_llm_model
                )
            else:
                self.logger.warning("No LLM configured, using fallback extraction")
                return None
        
        except Exception as e:
            self.logger.error("Failed to initialize LLM", error=str(e))
            return None
    
    async def extract_attributes(self, html_content: str, url: str) -> ProductData:
        """Extract product attributes from HTML content."""
        try:
            # Parse HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Clean and preprocess text
            cleaned_text = self.text_processor.clean_html_text(soup)
            
            # Extract basic attributes using rule-based methods
            basic_attributes = await self._extract_basic_attributes(soup, url)
            
            # Enhance with AI extraction if available
            if self.llm:
                ai_attributes = await self._ai_extract_attributes(cleaned_text, basic_attributes)
                enhanced_attributes = self._merge_attributes(basic_attributes, ai_attributes)
            else:
                enhanced_attributes = basic_attributes
            
            # Post-process and validate
            final_attributes = await self._post_process_attributes(enhanced_attributes, soup)
            
            self.logger.log_ai_extraction(
                text_length=len(cleaned_text),
                attributes_found=len(final_attributes.specifications),
                confidence=final_attributes.confidence_score,
                model=config.openai_model if config.openai_api_key else "rule-based"
            )
            
            return final_attributes
            
        except Exception as e:
            self.logger.error("Attribute extraction failed", url=url, error=str(e))
            raise
    
    async def _extract_basic_attributes(self, soup: BeautifulSoup, url: str) -> ProductData:
        """Extract basic attributes using rule-based methods."""
        
        # Extract title
        title = self._extract_title(soup)
        
        # Extract price
        price_info = self._extract_price_info(soup)
        
        # Extract description
        description = self._extract_description(soup)
        
        # Extract brand
        brand = self._extract_brand(soup)
        
        # Extract model/SKU
        model, sku = self._extract_model_sku(soup)
        
        # Extract images
        images = self._extract_images(soup, url)
        
        # Extract availability
        availability = self._extract_availability(soup)
        
        # Extract specifications
        specifications = self._extract_specifications(soup)
        
        # Classify category
        category = self._classify_category(title, description)
        
        return ProductData(
            name=title or "Unknown Product",
            description=description,
            brand=brand,
            model=model,
            sku=sku,
            price=price_info,
            category=category,
            availability=availability,
            images=images,
            specifications=specifications,
            source_url=url,
            confidence_score=self._calculate_basic_confidence(title, price_info, description)
        )
    
    async def _ai_extract_attributes(self, text: str, basic_attributes: ProductData) -> Dict[str, Any]:
        """Use AI to extract additional attributes."""
        try:
            # Create extraction prompt
            prompt = self._create_extraction_prompt(text, basic_attributes)
            
            # Get AI response
            if isinstance(self.llm, ChatOpenAI):
                messages = [
                    SystemMessage(content="You are an expert at extracting product information from Dutch e-commerce websites."),
                    HumanMessage(content=prompt)
                ]
                response = await self.llm.agenerate([messages])
                result = response.generations[0][0].text
            else:
                result = await self.llm.agenerate([prompt])
                result = result.generations[0][0].text
            
            # Parse AI response
            return self._parse_ai_response(result)
            
        except Exception as e:
            self.logger.error("AI extraction failed", error=str(e))
            return {}
    
    def _create_extraction_prompt(self, text: str, basic_attributes: ProductData) -> str:
        """Create prompt for AI attribute extraction."""
        return f"""
Extract detailed product information from this Dutch e-commerce product text.

Current basic information:
- Name: {basic_attributes.name}
- Price: {basic_attributes.price.original_text if basic_attributes.price else 'Not found'}
- Brand: {basic_attributes.brand or 'Not found'}

Product text:
{text[:2000]}  # Limit text length

Please extract and return a JSON object with the following information:
{{
    "enhanced_name": "More detailed product name",
    "brand": "Product brand/manufacturer",
    "model": "Product model or type",
    "category": "Product category",
    "specifications": [
        {{"name": "spec_name", "value": "spec_value", "confidence": 0.9}}
    ],
    "features": ["feature1", "feature2"],
    "materials": ["material1", "material2"],
    "dimensions": "dimensions if available",
    "weight": "weight if available",
    "color": "color if available",
    "warranty": "warranty information",
    "country_of_origin": "country if available"
}}

Focus on Dutch language terms and e-commerce specific information.
Only include information you are confident about.
"""
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response into structured data."""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        # Fallback: parse key-value pairs
        return self._parse_key_value_response(response)
    
    def _parse_key_value_response(self, response: str) -> Dict[str, Any]:
        """Parse response as key-value pairs."""
        result = {}
        lines = response.split('\n')
        
        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower().replace(' ', '_')
                value = value.strip()
                
                if value and value != 'Not found':
                    result[key] = value
        
        return result
    
    def _merge_attributes(self, basic: ProductData, ai_enhanced: Dict[str, Any]) -> ProductData:
        """Merge basic and AI-enhanced attributes."""
        
        # Update basic attributes with AI enhancements
        if 'enhanced_name' in ai_enhanced and ai_enhanced['enhanced_name']:
            basic.name = ai_enhanced['enhanced_name']
        
        if 'brand' in ai_enhanced and ai_enhanced['brand']:
            basic.brand = ai_enhanced['brand']
        
        if 'model' in ai_enhanced and ai_enhanced['model']:
            basic.model = ai_enhanced['model']
        
        # Add AI-extracted specifications
        if 'specifications' in ai_enhanced:
            for spec in ai_enhanced['specifications']:
                if isinstance(spec, dict) and 'name' in spec and 'value' in spec:
                    basic.specifications.append(ExtractedAttribute(
                        name=spec['name'],
                        value=spec['value'],
                        confidence=spec.get('confidence', 0.8)
                    ))
        
        # Add features
        if 'features' in ai_enhanced and isinstance(ai_enhanced['features'], list):
            basic.features.extend(ai_enhanced['features'])
        
        # Add additional specifications from other fields
        for field in ['dimensions', 'weight', 'color', 'warranty', 'country_of_origin']:
            if field in ai_enhanced and ai_enhanced[field]:
                basic.specifications.append(ExtractedAttribute(
                    name=field.replace('_', ' ').title(),
                    value=ai_enhanced[field],
                    confidence=0.8
                ))
        
        return basic
    
    async def _post_process_attributes(self, attributes: ProductData, soup: BeautifulSoup) -> ProductData:
        """Post-process and validate extracted attributes."""
        
        # Validate and clean name
        if attributes.name:
            attributes.name = self.text_processor.clean_product_name(attributes.name)
        
        # Validate and normalize price
        if attributes.price:
            attributes.price = self.price_processor.normalize_price(attributes.price)
        
        # Remove duplicate specifications
        attributes.specifications = self._deduplicate_specifications(attributes.specifications)
        
        # Update confidence score
        attributes.confidence_score = self._calculate_final_confidence(attributes)
        
        return attributes
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product title."""
        selectors = [
            'h1',
            '.product-title',
            '.product-name',
            '[data-product-title]',
            '.title',
            'title'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                title = element.get_text().strip()
                if len(title) > 5:  # Reasonable title length
                    return title
        
        return None
    
    def _extract_price_info(self, soup: BeautifulSoup) -> Optional[PriceInfo]:
        """Extract price information."""
        price_selectors = [
            '.price',
            '.prijs',
            '[data-price]',
            '.product-price',
            '.money'
        ]
        
        for selector in price_selectors:
            elements = soup.select(selector)
            for element in elements:
                price_text = element.get_text().strip()
                price_info = self.price_processor.extract_price(price_text)
                if price_info:
                    return price_info
        
        return None
    
    def _extract_description(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product description."""
        desc_selectors = [
            '.product-description',
            '.description',
            '.product-details',
            '.omschrijving',
            '.beschrijving'
        ]
        
        for selector in desc_selectors:
            element = soup.select_one(selector)
            if element:
                desc = element.get_text().strip()
                if len(desc) > 20:
                    return self.text_processor.clean_description(desc)
        
        return None
    
    def _extract_brand(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product brand."""
        brand_selectors = [
            '.brand',
            '.merk',
            '[data-brand]',
            '.manufacturer',
            '.fabrikant'
        ]
        
        for selector in brand_selectors:
            element = soup.select_one(selector)
            if element:
                brand = element.get_text().strip()
                if brand and len(brand) < 50:
                    return brand
        
        return None
    
    def _extract_model_sku(self, soup: BeautifulSoup) -> Tuple[Optional[str], Optional[str]]:
        """Extract model and SKU."""
        model = None
        sku = None
        
        # Model selectors
        model_selectors = ['.model', '.type', '[data-model]']
        for selector in model_selectors:
            element = soup.select_one(selector)
            if element:
                model = element.get_text().strip()
                break
        
        # SKU selectors
        sku_selectors = ['.sku', '.artikelnummer', '[data-sku]', '.product-code']
        for selector in sku_selectors:
            element = soup.select_one(selector)
            if element:
                sku = element.get_text().strip()
                break
        
        return model, sku
    
    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract product images."""
        images = []
        
        img_selectors = [
            '.product-image img',
            '.product-photo img',
            '[data-product-image]',
            '.gallery img'
        ]
        
        for selector in img_selectors:
            elements = soup.select(selector)
            for img in elements:
                src = img.get('src') or img.get('data-src')
                if src:
                    if src.startswith('//'):
                        src = 'https:' + src
                    elif src.startswith('/'):
                        from urllib.parse import urljoin
                        src = urljoin(base_url, src)
                    
                    if src.startswith('http') and src not in images:
                        images.append(src)
        
        return images[:5]
    
    def _extract_availability(self, soup: BeautifulSoup) -> AvailabilityStatus:
        """Extract availability status."""
        availability_selectors = ['.stock', '.availability', '.voorraad']
        
        for selector in availability_selectors:
            element = soup.select_one(selector)
            if element:
                text = element.get_text().lower()
                
                for status, indicators in self.dutch_patterns['availability_indicators'].items():
                    if any(indicator in text for indicator in indicators):
                        if status == 'in_stock':
                            return AvailabilityStatus.IN_STOCK
                        elif status == 'out_of_stock':
                            return AvailabilityStatus.OUT_OF_STOCK
                        elif status == 'limited':
                            return AvailabilityStatus.LIMITED_STOCK
        
        return AvailabilityStatus.UNKNOWN
    
    def _extract_specifications(self, soup: BeautifulSoup) -> List[ExtractedAttribute]:
        """Extract product specifications."""
        specifications = []
        
        # Look for specification tables
        spec_tables = soup.select('.specifications table, .specs table, .product-specs table')
        
        for table in spec_tables:
            rows = table.select('tr')
            for row in rows:
                cells = row.select('td, th')
                if len(cells) >= 2:
                    name = cells[0].get_text().strip()
                    value = cells[1].get_text().strip()
                    
                    if name and value:
                        specifications.append(ExtractedAttribute(
                            name=name,
                            value=value,
                            confidence=0.9
                        ))
        
        return specifications
    
    def _classify_category(self, title: str, description: str) -> ProductCategory:
        """Classify product category."""
        text = (title + ' ' + (description or '')).lower()
        
        category_keywords = {
            ProductCategory.TOOLS: ['tool', 'gereedschap', 'boormachine', 'zaag', 'hamer'],
            ProductCategory.DOOR_HARDWARE: ['deur', 'slot', 'beslag', 'scharnieren', 'klink'],
            ProductCategory.GARDEN: ['tuin', 'garden', 'plant', 'bloem', 'gazon'],
            ProductCategory.CONSTRUCTION: ['bouw', 'construction', 'cement', 'steen', 'beton'],
            ProductCategory.HARDWARE: ['ijzer', 'hardware', 'bout', 'schroef', 'moer'],
            ProductCategory.INDUSTRIAL: ['industrieel', 'industrial', 'machine', 'apparaat']
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in text for keyword in keywords):
                return category
        
        return ProductCategory.OTHER
    
    def _calculate_basic_confidence(self, title: Optional[str], price: Optional[PriceInfo], 
                                  description: Optional[str]) -> float:
        """Calculate basic confidence score."""
        score = 0.0
        
        if title:
            score += 0.4
        if price and price.amount:
            score += 0.3
        if description:
            score += 0.2
        
        return min(score, 1.0)
    
    def _calculate_final_confidence(self, attributes: ProductData) -> float:
        """Calculate final confidence score."""
        score = 0.0
        
        # Basic attributes
        if attributes.name:
            score += 0.3
        if attributes.price:
            score += 0.2
        if attributes.description:
            score += 0.1
        if attributes.brand:
            score += 0.1
        
        # Additional attributes
        if attributes.specifications:
            score += min(len(attributes.specifications) * 0.05, 0.2)
        if attributes.images:
            score += 0.1
        
        return min(score, 1.0)
    
    def _deduplicate_specifications(self, specifications: List[ExtractedAttribute]) -> List[ExtractedAttribute]:
        """Remove duplicate specifications."""
        seen = set()
        unique_specs = []
        
        for spec in specifications:
            key = (spec.name.lower(), spec.value.lower())
            if key not in seen:
                seen.add(key)
                unique_specs.append(spec)
        
        return unique_specs
