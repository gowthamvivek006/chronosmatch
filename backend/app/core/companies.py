"""Catalog of actively traded companies, ticker symbols, sectors, and reference prices."""
from typing import Dict, List, Optional


COMPANIES_DATA: List[Dict] = [
    # Top IT & Technology
    {
        "symbol": "INFY",
        "name": "Infosys Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 1850.00,
        "description": "Global leader in next-generation digital services and consulting."
    },
    {
        "symbol": "TCS",
        "name": "Tata Consultancy Services Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 4150.00,
        "description": "India's largest multinational IT services and consulting company."
    },
    {
        "symbol": "HCLTECH",
        "name": "HCL Technologies Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 1780.00,
        "description": "Leading global technology services and software enterprise."
    },
    {
        "symbol": "WIPRO",
        "name": "Wipro Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 540.00,
        "description": "Pioneering IT, consulting, and business process services provider."
    },
    {
        "symbol": "TECHM",
        "name": "Tech Mahindra Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 1620.00,
        "description": "Digital transformation, networking, and telecom IT solutions."
    },

    # Banking & Financial Services
    {
        "symbol": "HDFCBANK",
        "name": "HDFC Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1680.00,
        "description": "Largest private sector bank in India by market capitalization."
    },
    {
        "symbol": "ICICIBANK",
        "name": "ICICI Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1240.00,
        "description": "Leading Indian multinational bank and financial services provider."
    },
    {
        "symbol": "SBIN",
        "name": "State Bank of India",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 825.00,
        "description": "India's largest public sector bank and statutory corporation."
    },
    {
        "symbol": "KOTAKBANK",
        "name": "Kotak Mahindra Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1760.00,
        "description": "Prominent commercial banking, wealth management, and investment firm."
    },
    {
        "symbol": "AXISBANK",
        "name": "Axis Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1180.00,
        "description": "Third largest private sector bank offering broad financial solutions."
    },
    {
        "symbol": "INDUSINDBK",
        "name": "IndusInd Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1420.00,
        "description": "Specialized retail, commercial, and vehicle financing bank."
    },
    {
        "symbol": "BAJFINANCE",
        "name": "Bajaj Finance Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 7100.00,
        "description": "Premier non-banking financial company specializing in consumer credit."
    },
    {
        "symbol": "BAJAJFINSV",
        "name": "Bajaj Finserv Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 1720.00,
        "description": "Financial conglomerate spanning lending, asset management, and insurance."
    },
    {
        "symbol": "SHRIRAMFIN",
        "name": "Shriram Finance Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 3200.00,
        "description": "India's largest retail asset financing non-banking finance firm."
    },
    {
        "symbol": "LICI",
        "name": "Life Insurance Corp of India",
        "sector": "Banking & Financials",
        "category": "NIFTY 50",
        "reference_price": 980.00,
        "description": "India's largest public life insurance and investment corporation."
    },
    {
        "symbol": "JIOFIN",
        "name": "Jio Financial Services Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY Next 50",
        "reference_price": 340.00,
        "description": "Next-gen tech-driven financial services, payments, and wealth ecosystem."
    },

    # Energy, Oil & Utilities
    {
        "symbol": "RELIANCE",
        "name": "Reliance Industries Ltd",
        "sector": "Energy & Conglomerate",
        "category": "NIFTY 50",
        "reference_price": 2950.00,
        "description": "India's most valuable enterprise spanning energy, petrochemicals, retail, and 5G."
    },
    {
        "symbol": "ONGC",
        "name": "Oil & Natural Gas Corp Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 290.00,
        "description": "Largest crude oil and natural gas exploration and production company."
    },
    {
        "symbol": "NTPC",
        "name": "NTPC Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 410.00,
        "description": "India's premier power generation conglomerate driving renewable transition."
    },
    {
        "symbol": "POWERGRID",
        "name": "Power Grid Corp of India",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 330.00,
        "description": "Central transmission utility delivering electricity across interstate grids."
    },
    {
        "symbol": "COALINDIA",
        "name": "Coal India Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 490.00,
        "description": "World's single largest coal producer and vital energy supplier."
    },
    {
        "symbol": "BPCL",
        "name": "Bharat Petroleum Corp Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY 50",
        "reference_price": 340.00,
        "description": "Maharatna oil refining and retail marketing giant."
    },

    # Automobile & Mobility
    {
        "symbol": "TATAMOTORS",
        "name": "Tata Motors Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 940.00,
        "description": "Global automaker leading Indian electric vehicles, commercial vehicles, and JLR."
    },
    {
        "symbol": "MARUTI",
        "name": "Maruti Suzuki India Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 11800.00,
        "description": "India's highest market share passenger vehicle manufacturer."
    },
    {
        "symbol": "MM",
        "name": "Mahindra & Mahindra Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 2850.00,
        "description": "Pioneering Indian SUV maker and world's largest tractor producer."
    },
    {
        "symbol": "BAJAJAUTO",
        "name": "Bajaj Auto Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 9850.00,
        "description": "World's third-largest motorcycle manufacturer and leading exporter."
    },
    {
        "symbol": "EICHERMOT",
        "name": "Eicher Motors Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 4750.00,
        "description": "Maker of the iconic Royal Enfield middleweight premium motorcycles."
    },
    {
        "symbol": "HEROMOTOCO",
        "name": "Hero MotoCorp Ltd",
        "sector": "Automobile",
        "category": "NIFTY 50",
        "reference_price": 5100.00,
        "description": "World's largest two-wheeler manufacturer by unit volume."
    },

    # FMCG & Consumer Goods
    {
        "symbol": "ITC",
        "name": "ITC Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 480.00,
        "description": "Diversified multi-business conglomerate spanning FMCG, hotels, and paper."
    },
    {
        "symbol": "HINDUNILVR",
        "name": "Hindustan Unilever Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 2450.00,
        "description": "India's largest fast-moving consumer goods enterprise reaching 9/10 homes."
    },
    {
        "symbol": "NESTLEIND",
        "name": "Nestle India Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 2350.00,
        "description": "Global food and beverage powerhouse behind Maggi, Nescafe, and KitKat."
    },
    {
        "symbol": "BRITANNIA",
        "name": "Britannia Industries Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 5300.00,
        "description": "India's leading bakery, dairy, and snack brand company."
    },
    {
        "symbol": "TATACONSUM",
        "name": "Tata Consumer Products Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 1120.00,
        "description": "Integrated food and beverage company (Tata Tea, Tetley, Tata Salt)."
    },
    {
        "symbol": "TITAN",
        "name": "Titan Company Ltd",
        "sector": "Retail & Lifestyle",
        "category": "NIFTY 50",
        "reference_price": 3450.00,
        "description": "Tata group lifestyle leader in jewelry (Tanishq), watches, and eyewear."
    },
    {
        "symbol": "ASIANPAINT",
        "name": "Asian Paints Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY 50",
        "reference_price": 2950.00,
        "description": "India's largest and Asia's third largest paint and home decor company."
    },
    {
        "symbol": "TRENT",
        "name": "Trent Ltd",
        "sector": "Retail & Lifestyle",
        "category": "NIFTY 50",
        "reference_price": 7400.00,
        "description": "High-growth retail powerhouse operating Westside, Zudio, and Star Bazaar."
    },
    {
        "symbol": "ZOMATO",
        "name": "Zomato Ltd",
        "sector": "Consumer Tech",
        "category": "NIFTY Next 50",
        "reference_price": 260.00,
        "description": "India's premier online food delivery and quick-commerce (Blinkit) platform."
    },

    # Metals & Mining
    {
        "symbol": "TATASTEEL",
        "name": "Tata Steel Ltd",
        "sector": "Metals & Mining",
        "category": "NIFTY 50",
        "reference_price": 155.00,
        "description": "Among the top global steelmakers with extensive international operations."
    },
    {
        "symbol": "JSWSTEEL",
        "name": "JSW Steel Ltd",
        "sector": "Metals & Mining",
        "category": "NIFTY 50",
        "reference_price": 970.00,
        "description": "Flagship enterprise of JSW Group, India's leading integrated steel producer."
    },
    {
        "symbol": "HINDALCO",
        "name": "Hindalco Industries Ltd",
        "sector": "Metals & Mining",
        "category": "NIFTY 50",
        "reference_price": 680.00,
        "description": "World's largest aluminium rolling and recycling producer (Novelies subsidiary)."
    },

    # Pharmaceuticals & Healthcare
    {
        "symbol": "SUNPHARMA",
        "name": "Sun Pharma Industries Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 1750.00,
        "description": "Fourth largest specialty generic pharmaceutical company globally."
    },
    {
        "symbol": "CIPLA",
        "name": "Cipla Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 1550.00,
        "description": "Global pharmaceutical giant renowned for affordable respiratory treatments."
    },
    {
        "symbol": "DRREDDY",
        "name": "Dr. Reddy's Laboratories Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 6500.00,
        "description": "Leading science-led multinational pharmaceutical business."
    },
    {
        "symbol": "APOLLOHOSP",
        "name": "Apollo Hospitals Enterprise",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 6800.00,
        "description": "Largest healthcare chain in India operating hospitals and pharmacy network."
    },
    {
        "symbol": "DIVISLAB",
        "name": "Divi's Laboratories Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY 50",
        "reference_price": 5200.00,
        "description": "Top tier producer of active pharmaceutical ingredients (APIs)."
    },

    # Infrastructure, Industrials & Defense
    {
        "symbol": "LT",
        "name": "Larsen & Toubro Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 3620.00,
        "description": "India's EPC infrastructure, high-tech manufacturing, and defense champion."
    },
    {
        "symbol": "ADANIENT",
        "name": "Adani Enterprises Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 2980.00,
        "description": "Flagship business incubator of Adani Group across airports, roads, and green energy."
    },
    {
        "symbol": "ADANIPORTS",
        "name": "Adani Ports & SEZ Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 1420.00,
        "description": "India's largest commercial ports operator and end-to-end logistics provider."
    },
    {
        "symbol": "ULTRACEMCO",
        "name": "UltraTech Cement Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 11200.00,
        "description": "Third largest cement manufacturer in the world outside of China."
    },
    {
        "symbol": "GRASIM",
        "name": "Grasim Industries Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY 50",
        "reference_price": 2600.00,
        "description": "Aditya Birla flagship in viscose staple fiber, chemicals, and Birla Opus paints."
    },
    {
        "symbol": "BEL",
        "name": "Bharat Electronics Ltd",
        "sector": "Defense & Aerospace",
        "category": "NIFTY 50",
        "reference_price": 290.00,
        "description": "Premier aerospace and defense electronics manufacturer for Indian Armed Forces."
    },
    {
        "symbol": "HAL",
        "name": "Hindustan Aeronautics Ltd",
        "sector": "Defense & Aerospace",
        "category": "NIFTY Next 50",
        "reference_price": 4500.00,
        "description": "State-owned aerospace and defense company building fighter aircraft and helicopters."
    },

    # Telecom
    {
        "symbol": "BHARTIARTL",
        "name": "Bharti Airtel Ltd",
        "sector": "Telecommunications",
        "category": "NIFTY 50",
        "reference_price": 1650.00,
        "description": "Top 3 mobile service provider globally across India, South Asia, and Africa."
    },

    # Additional Technology & Software Leaders
    {
        "symbol": "LTIM",
        "name": "LTIMindtree Ltd",
        "sector": "Information Technology",
        "category": "NIFTY 50",
        "reference_price": 5900.00,
        "description": "Global technology consulting and digital solutions enterprise."
    },
    {
        "symbol": "PERSISTENT",
        "name": "Persistent Systems Ltd",
        "sector": "Information Technology",
        "category": "NIFTY Next 50",
        "reference_price": 5200.00,
        "description": "Digital engineering and enterprise modernization software specialist."
    },
    {
        "symbol": "COFORGE",
        "name": "Coforge Ltd",
        "sector": "Information Technology",
        "category": "NIFTY Next 50",
        "reference_price": 7800.00,
        "description": "Domain-focused IT solutions provider in insurance, travel, and banking."
    },
    {
        "symbol": "MPHASIS",
        "name": "Mphasis Ltd",
        "sector": "Information Technology",
        "category": "NIFTY Next 50",
        "reference_price": 2900.00,
        "description": "Next-generation cloud and cognitive software engineering services."
    },
    {
        "symbol": "KPITTECH",
        "name": "KPIT Technologies Ltd",
        "sector": "Information Technology",
        "category": "NIFTY Next 50",
        "reference_price": 1700.00,
        "description": "Global software partner pioneering autonomous driving and electric mobility."
    },
    {
        "symbol": "OFSS",
        "name": "Oracle Financial Services Software",
        "sector": "Information Technology",
        "category": "NIFTY Next 50",
        "reference_price": 11400.00,
        "description": "World-class core banking and financial technology solutions."
    },

    # Additional Banking & Financial Institutions
    {
        "symbol": "PNB",
        "name": "Punjab National Bank",
        "sector": "Banking & Financials",
        "category": "NIFTY Next 50",
        "reference_price": 105.00,
        "description": "Second largest public sector bank in India with expansive nationwide branch network."
    },
    {
        "symbol": "BANKBARODA",
        "name": "Bank of Baroda",
        "sector": "Banking & Financials",
        "category": "NIFTY Next 50",
        "reference_price": 250.00,
        "description": "Leading Indian international public sector banking corporation."
    },
    {
        "symbol": "CANBK",
        "name": "Canara Bank",
        "sector": "Banking & Financials",
        "category": "NIFTY Next 50",
        "reference_price": 102.00,
        "description": "Prominent state-owned commercial bank delivering digital and retail banking."
    },
    {
        "symbol": "IDFCFIRSTB",
        "name": "IDFC FIRST Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY Next 50",
        "reference_price": 72.00,
        "description": "Fast-growing universal private bank renowned for customer-first retail loans."
    },
    {
        "symbol": "FEDERALBNK",
        "name": "Federal Bank Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY Next 50",
        "reference_price": 205.00,
        "description": "Pioneering private commercial bank with high NRI remittance presence."
    },
    {
        "symbol": "CHOLAFIN",
        "name": "Cholamandalam Investment & Finance",
        "sector": "Banking & Financials",
        "category": "NIFTY Next 50",
        "reference_price": 1280.00,
        "description": "Premier non-banking vehicle financing and home equity loan provider."
    },
    {
        "symbol": "MUTHOOTFIN",
        "name": "Muthoot Finance Ltd",
        "sector": "Banking & Financials",
        "category": "NIFTY Next 50",
        "reference_price": 1950.00,
        "description": "Largest gold financing non-banking financial company in India."
    },
    {
        "symbol": "PAYTM",
        "name": "One97 Communications Ltd",
        "sector": "Consumer Tech",
        "category": "NIFTY Next 50",
        "reference_price": 820.00,
        "description": "India's pioneer in mobile QR payments, soundboxes, and digital commerce."
    },

    # Additional Power, Renewable Energy & Gas
    {
        "symbol": "TATAPOWER",
        "name": "Tata Power Company Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY Next 50",
        "reference_price": 430.00,
        "description": "Integrated power generation and green EV charging ecosystem provider."
    },
    {
        "symbol": "ADANIGREEN",
        "name": "Adani Green Energy Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY Next 50",
        "reference_price": 1650.00,
        "description": "Largest renewable energy company in India operating mega solar and wind parks."
    },
    {
        "symbol": "ADANIPOWER",
        "name": "Adani Power Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY Next 50",
        "reference_price": 610.00,
        "description": "Largest private thermal power producer in India."
    },
    {
        "symbol": "IOC",
        "name": "Indian Oil Corporation Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY Next 50",
        "reference_price": 140.00,
        "description": "Largest national oil company and refining Maharatna."
    },
    {
        "symbol": "GAIL",
        "name": "GAIL India Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY Next 50",
        "reference_price": 200.00,
        "description": "India's principal natural gas transmission and petrochemical enterprise."
    },
    {
        "symbol": "NHPC",
        "name": "NHPC Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY Next 50",
        "reference_price": 90.00,
        "description": "Premier hydroelectric power development public undertaking."
    },
    {
        "symbol": "SJVN",
        "name": "SJVN Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY Next 50",
        "reference_price": 115.00,
        "description": "Leading hydroelectric and solar power joint venture enterprise."
    },
    {
        "symbol": "SUZLON",
        "name": "Suzlon Energy Ltd",
        "sector": "Energy & Utilities",
        "category": "NIFTY Next 50",
        "reference_price": 65.00,
        "description": "Market leader in wind turbine manufacturing and renewable EPC."
    },

    # Additional Automobile & Mobility
    {
        "symbol": "TVSMOTOR",
        "name": "TVS Motor Company Ltd",
        "sector": "Automobile",
        "category": "NIFTY Next 50",
        "reference_price": 2450.00,
        "description": "Internationally acclaimed two- and three-wheeler manufacturer and EV innovator."
    },
    {
        "symbol": "MOTHERSON",
        "name": "Samvardhana Motherson International",
        "sector": "Automobile",
        "category": "NIFTY Next 50",
        "reference_price": 165.00,
        "description": "Top-tier global automotive component supplier for wiring harnesses and mirrors."
    },
    {
        "symbol": "BHARATFORG",
        "name": "Bharat Forge Ltd",
        "sector": "Automobile",
        "category": "NIFTY Next 50",
        "reference_price": 1400.00,
        "description": "Global leader in high-precision automotive forging, aerospace, and defense artillery."
    },
    {
        "symbol": "BOSCHLTD",
        "name": "Bosch Ltd",
        "sector": "Automobile",
        "category": "NIFTY Next 50",
        "reference_price": 34000.00,
        "description": "Pioneering technology provider in automotive powertrains, safety, and IoT."
    },
    {
        "symbol": "MRF",
        "name": "MRF Ltd",
        "sector": "Automobile",
        "category": "NIFTY Next 50",
        "reference_price": 132000.00,
        "description": "India's highest value stock and premier tire manufacturing giant."
    },

    # Additional FMCG, Retail & Consumer Tech
    {
        "symbol": "DMART",
        "name": "Avenue Supermarts Ltd",
        "sector": "Retail & Lifestyle",
        "category": "NIFTY Next 50",
        "reference_price": 3950.00,
        "description": "Operator of DMart, India's most profitable supermarket and discount chain."
    },
    {
        "symbol": "VBL",
        "name": "Varun Beverages Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY Next 50",
        "reference_price": 590.00,
        "description": "Key global franchisee of PepsiCo producing carbonated soft drinks and juices."
    },
    {
        "symbol": "DABUR",
        "name": "Dabur India Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY Next 50",
        "reference_price": 520.00,
        "description": "World's largest Ayurvedic and natural healthcare company."
    },
    {
        "symbol": "MARICO",
        "name": "Marico Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY Next 50",
        "reference_price": 640.00,
        "description": "Leading consumer goods company behind Parachute and Saffola."
    },
    {
        "symbol": "GODREJCP",
        "name": "Godrej Consumer Products Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY Next 50",
        "reference_price": 1250.00,
        "description": "Major personal care, home care, and household insecticide enterprise."
    },
    {
        "symbol": "COLPAL",
        "name": "Colgate-Palmolive (India) Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY Next 50",
        "reference_price": 3200.00,
        "description": "Household brand leader in oral care toothpaste and hygiene products."
    },
    {
        "symbol": "PIDILITIND",
        "name": "Pidilite Industries Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY Next 50",
        "reference_price": 3050.00,
        "description": "India's undisputed market leader in consumer adhesives (Fevicol) and sealants."
    },
    {
        "symbol": "HAVELLS",
        "name": "Havells India Ltd",
        "sector": "Consumer Goods & FMCG",
        "category": "NIFTY Next 50",
        "reference_price": 1750.00,
        "description": "Premier fast-moving electrical goods (FMEG) and Lloyd appliances maker."
    },
    {
        "symbol": "SWIGGY",
        "name": "Swiggy Ltd",
        "sector": "Consumer Tech",
        "category": "NIFTY Next 50",
        "reference_price": 480.00,
        "description": "Consumer technology leader in on-demand food delivery and Instamart quick commerce."
    },

    # Additional Metals & Mining
    {
        "symbol": "VEDL",
        "name": "Vedanta Ltd",
        "sector": "Metals & Mining",
        "category": "NIFTY Next 50",
        "reference_price": 480.00,
        "description": "Diversified natural resources conglomerate across zinc, lead, silver, and aluminium."
    },
    {
        "symbol": "NMDC",
        "name": "NMDC Ltd",
        "sector": "Metals & Mining",
        "category": "NIFTY Next 50",
        "reference_price": 220.00,
        "description": "India's single largest iron ore producer and mineral explorer."
    },
    {
        "symbol": "NATIONALUM",
        "name": "National Aluminium Co Ltd",
        "sector": "Metals & Mining",
        "category": "NIFTY Next 50",
        "reference_price": 230.00,
        "description": "Navratna PSU operating low-cost bauxite-alumina-aluminium complexes."
    },

    # Additional Pharmaceuticals & Healthcare
    {
        "symbol": "LUPIN",
        "name": "Lupin Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY Next 50",
        "reference_price": 2100.00,
        "description": "Global pharmaceutical company with deep strengths in respiratory and anti-infectives."
    },
    {
        "symbol": "TORNTPHARM",
        "name": "Torrent Pharmaceuticals Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY Next 50",
        "reference_price": 3300.00,
        "description": "Specialty pharmaceutical leader in cardiovascular, CNS, and gastrointestinal therapeutics."
    },
    {
        "symbol": "AUROPHARMA",
        "name": "Aurobindo Pharma Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY Next 50",
        "reference_price": 1260.00,
        "description": "Major international generic formulation and active pharmaceutical ingredient producer."
    },
    {
        "symbol": "MANKIND",
        "name": "Mankind Pharma Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY Next 50",
        "reference_price": 2600.00,
        "description": "Fourth largest domestic formulation manufacturer with prominent OTC brands."
    },
    {
        "symbol": "BIOCON",
        "name": "Biocon Ltd",
        "sector": "Healthcare & Pharma",
        "category": "NIFTY Next 50",
        "reference_price": 330.00,
        "description": "Global biopharmaceutical champion advancing affordable insulins and biosimilars."
    },

    # Real Estate, Infrastructure & Rail Engineering
    {
        "symbol": "DLF",
        "name": "DLF Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY Next 50",
        "reference_price": 840.00,
        "description": "India's premier real estate developer with blue-chip office and residential portfolios."
    },
    {
        "symbol": "GODREJPROP",
        "name": "Godrej Properties Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY Next 50",
        "reference_price": 2900.00,
        "description": "Leading residential property developer with pan-India metropolitan developments."
    },
    {
        "symbol": "IRFC",
        "name": "Indian Railway Finance Corporation",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY Next 50",
        "reference_price": 150.00,
        "description": "Dedicated market borrowing arm for Indian Railways rolling stock and infra assets."
    },
    {
        "symbol": "RVNL",
        "name": "Rail Vikas Nigam Ltd",
        "sector": "Infrastructure & Engineering",
        "category": "NIFTY Next 50",
        "reference_price": 440.00,
        "description": "Major project development and rail connectivity engineering undertaking."
    },

    # Defense & Maritime
    {
        "symbol": "MAZDOCK",
        "name": "Mazagon Dock Shipbuilders Ltd",
        "sector": "Defense & Aerospace",
        "category": "NIFTY Next 50",
        "reference_price": 4200.00,
        "description": "India's premier warship and submarine builder for the Indian Navy."
    },
    {
        "symbol": "COCHINSHIP",
        "name": "Cochin Shipyard Ltd",
        "sector": "Defense & Aerospace",
        "category": "NIFTY Next 50",
        "reference_price": 1550.00,
        "description": "Builder of INS Vikrant, India's first indigenous aircraft carrier."
    },
    {
        "symbol": "BHEL",
        "name": "Bharat Heavy Electricals Ltd",
        "sector": "Defense & Aerospace",
        "category": "NIFTY Next 50",
        "reference_price": 240.00,
        "description": "Maharatna heavy power engineering and naval gun mount manufacturer."
    },
]

COMPANIES_BY_SYMBOL: Dict[str, Dict] = {c["symbol"]: c for c in COMPANIES_DATA}
ALL_SYMBOLS: List[str] = [c["symbol"] for c in COMPANIES_DATA]


def get_all_companies() -> List[Dict]:
    """Retrieve full catalog of trading companies."""
    return COMPANIES_DATA


def get_company(symbol: str) -> Optional[Dict]:
    """Look up company metadata by ticker symbol."""
    return COMPANIES_BY_SYMBOL.get(symbol.strip().upper())


def get_reference_price(symbol: str) -> float:
    """Return fallback reference price for symbol or 500.0 if unlisted."""
    comp = get_company(symbol)
    if comp:
        return comp["reference_price"]
    return 500.0
