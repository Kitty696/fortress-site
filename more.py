# Specialist lending pages, location pages and guides. Edit copy here, then run build.py.
# Figures from government sources are listed in each page's "sources" with the date they were checked.

CHECKED = "24 December 2026"

# Search titles for the seven main lending pages (content.py holds the rest of their copy)
TITLES = {
    "investment-lending": "Investment Property Loans and Portfolio Lending",
    "construction-finance": "Construction Loans and Building Finance",
    "smsf-lending": "SMSF Loans for Business Property",
    "refinancing": "Home Loan Refinancing and Restructure",
    "home-loans": "Home Loans for Buyers and Upgraders",
    "commercial-lending": "Commercial Property and Business Loans",
    "asset-finance": "Asset, Vehicle and Equipment Finance",
}

S_FHB = ("Housing Australia: 5% Deposit Scheme property price caps", "https://www.firsthomebuyers.gov.au/australian-government-5-percent-deposit-scheme/property-price-caps")
S_FHB2 = ("Australian Government 5% Deposit Scheme", "https://firsthomebuyers.gov.au/australian-government-5-percent-deposit-scheme")
S_NSW = ("NSW Government: First Home Buyers Assistance Scheme", "https://www.nsw.gov.au/housing-and-construction/buying-and-selling-property/home-buying-assistance/first-home-buyers-assistance-scheme")
S_NSWG = ("NSW Government: First Home Owner (New Home) Grant", "https://www.nsw.gov.au/housing-and-construction/buying-and-selling-property/home-buying-assistance/first-home-owner-new-home-grant")
S_WA = ("RevenueWA: First home owner rate of duty", "https://www.wa.gov.au/government/publications/first-home-owner-rate-of-duty")
S_WAG = ("WA Government: 2026-27 housing taxation package", "https://www.wa.gov.au/government/announcements/2026-27-housing-taxation-package")
S_SA = ("RevenueSA: Stamp duty relief for first home buyers", "https://revenuesa.sa.gov.au/stampduty/first-home-buyer-relief")
S_SAG = ("RevenueSA: First Home Owner Grant", "https://www.revenuesa.sa.gov.au/FHOG")
S_ATO = ("ATO: Changes to limited recourse borrowing arrangements", "https://www.ato.gov.au/individuals-and-families/super-for-individuals-and-families/self-managed-super-funds-smsf/smsf-investing/restrictions-on-smsf-investments/smsf-borrowing-restrictions/limited-recourse-borrowing-arrangements/changes-to-limited-recourse-borrowing-arrangements")
S_APRA = ("APRA: Limit on high debt-to-income home loans", "https://www.apra.gov.au/news-and-publications/apra-to-limit-high-debt-to-income-home-loans-to-constrain-riskier-lending")
S_APRA2 = ("APRA: Macroprudential settings update, November 2026", "https://www.apra.gov.au/news-and-publications/update-apras-macroprudential-settings-november-2026")
S_IAWO = ("ATO: $20,000 instant asset write-off", "https://www.ato.gov.au/businesses-and-organisations/small-business-newsroom/20000-instant-asset-writeoff-iawo-here-to-stay")

SPECIALIST = [
    {
        "slug": "first-home-buyers", "parent": "home-loans", "calc": "stamp-duty-calculator",
        "name": "First home buyers", "short": "First home buyers", "enquiry": "Home loan",
        "title": "First Home Buyer Loans: 5% Deposit and Schemes",
        "blurb": "Borrowing capacity, deposit options and the government schemes that apply where you are buying.",
        "tags": ["5% deposit", "Duty concessions", "Pre-approval"],
        "meta": "First home buyer loans explained: the 5% Deposit Scheme and its price caps, state duty concessions and grants, and what lenders look for.",
        "lede": "What you can borrow, what you need in cash, and which schemes apply before you make an offer.",
        "intro": [
            "A first purchase turns on two separate numbers: the amount a lender will advance, and the cash you need to complete. Schemes and concessions change the second. They do not change the first, because the lender still has to be satisfied that you can meet the repayments.",
            "We work through both before you start making offers, then check which federal and state measures apply to the property and the postcode.",
        ],
        "scenarios": [
            ("A 5% deposit", "The Australian Government 5% Deposit Scheme lets eligible first home buyers borrow with a 5% deposit and no lenders mortgage insurance, up to a price cap set by location."),
            ("Single parents and guardians", "Eligible single parents and legal guardians can use the same scheme with a minimum 2% deposit."),
            ("A family guarantee", "A parent's property supports part of the loan in place of a larger deposit. Each guarantor should take independent legal advice."),
            ("Building or buying new", "State grants and some duty concessions are limited to new homes, so the type of property can change the cash you need."),
        ],
        "table": ("5% Deposit Scheme price caps", ["State", "Capital city and listed regional centres", "Other areas"], [
            ["New South Wales", "$1,500,000", "$800,000"], ["Victoria", "$950,000", "$650,000"], ["Queensland", "$1,000,000", "$700,000"],
            ["Western Australia", "$850,000", "$600,000"], ["South Australia", "$900,000", "$500,000"], ["Tasmania", "$700,000", "$550,000"]],
            "Both the price and the lender's valuation must be at or below the cap. The scheme is available only through participating lenders. Check the postcode with Housing Australia's search tool, which also covers the territories."),
        "considerations": [
            ("Genuine savings", "Many lenders want to see part of the deposit built up over time. Gifts and grants are treated differently from one lender to the next."),
            ("Upfront costs", "Allow for transfer duty where it applies, conveyancing, inspections and lender fees in addition to the deposit."),
            ("Existing debts", "Credit card limits, car loans, personal loans and study debt can all reduce what you can borrow, even where the balance is small."),
            ("A small deposit", "A smaller deposit gets you in sooner. It also means a larger loan, more interest over time and less room if the property falls in value."),
        ],
        "documents": ["Identification for each borrower", "Two recent payslips and your employment details", "Three months of savings statements", "Statements for credit cards, loans and study debt", "Details of any gift or guarantee", "Two years of tax returns, if self-employed"],
        "faqs": [
            ("Is there an income limit for the 5% Deposit Scheme?", "No. Income caps were removed on 1 October 2025. Price caps still apply, and you must live in the home."),
            ("Do I still pay stamp duty with a 5% deposit?", "Possibly. The scheme deals with the deposit and mortgage insurance. Transfer duty is set by each state, with its own first home buyer rules."),
            ("Does the government pay part of my deposit?", "Not under this scheme. It gives the lender a guarantee. You owe the whole loan and are responsible for all repayments."),
        ],
        "sources": [S_FHB2, S_FHB],
        "related": ["home-loans", "mortgage-broker-perth", "mortgage-broker-adelaide"],
    },
    {
        "slug": "self-employed-home-loans", "parent": "home-loans", "calc": "borrowing-power-calculator",
        "name": "Self-employed home loans", "short": "Self-employed", "enquiry": "Home loan",
        "title": "Self-Employed Home Loans and Low Doc Options",
        "blurb": "Income from a business, trust or contracting, presented the way each lender assesses it.",
        "tags": ["Sole traders", "Companies and trusts", "Alternative documentation"],
        "meta": "Home loans for self-employed borrowers: how lenders read business, trust and contractor income, which documents they need, and low doc options.",
        "lede": "Your tax return is written to be accurate about tax. A lender reads it for something else.",
        "intro": [
            "Two lenders can look at the same financial statements and reach very different borrowing figures. One averages two years of income and another uses the latest year. One adds back depreciation and one-off costs and another does not.",
            "We read the financials first, identify the income each lender will accept, and choose the lender on that basis.",
        ],
        "scenarios": [
            ("Sole traders and partnerships", "Net profit is the starting point, with add-backs such as depreciation considered under each lender's policy."),
            ("Companies and trusts", "Salary, dividends, distributions and retained profit are each treated differently, and the entity's own debts count."),
            ("Contractors", "Some lenders treat a contractor with steady work more like an employee. Contract history and industry matter."),
            ("Newer businesses", "Many lenders ask for two years of trading. Some consider less, particularly where you worked in the same field beforehand."),
        ],
        "considerations": [
            ("Full documentation", "Usually two years of personal and business tax returns, financial statements and notices of assessment."),
            ("Alternative documentation", "Some lenders accept business activity statements, bank statements or an accountant's letter instead. These loans generally cost more and need a larger deposit."),
            ("Tax debts", "An outstanding tax debt or a payment plan narrows the choice of lender. Tell us early so it can be dealt with openly."),
            ("Timing", "Lodging a stronger year before applying can change the outcome. So can a weaker one. We look at timing before we recommend a lender."),
        ],
        "documents": ["Identification for each borrower", "Two years of personal tax returns and notices of assessment", "Two years of business financial statements and tax returns", "Recent business activity statements", "Trust deed or company details, where relevant", "Statements for personal and business debts"],
        "faqs": [
            ("Can I get a home loan with one year of tax returns?", "Sometimes. A smaller group of lenders considers one year of financials, usually with conditions on deposit, industry or prior experience."),
            ("What is a low doc loan?", "A loan where income is verified with documents other than full tax returns, such as activity statements or an accountant's letter. The lender must still be satisfied that you can afford it."),
            ("Do business debts count against me?", "Often. Lenders look at whether the business services its own debts from its own income, and at any personal guarantees you have given."),
        ],
        "related": ["home-loans", "tradie-vehicle-equipment-finance", "commercial-lending"],
    },
    {
        "slug": "bridging-loans", "parent": "home-loans", "calc": "equity-calculator",
        "name": "Bridging loans", "short": "Bridging loans", "enquiry": "Home loan",
        "title": "Bridging Loans: Buy Before You Sell",
        "blurb": "Short-term finance that covers the gap when a purchase settles before a sale.",
        "tags": ["Buy before you sell", "Peak and end debt", "Defined exit"],
        "meta": "How bridging loans work when you buy before you sell: peak debt, end debt, capitalised interest, the risks if a sale is delayed, and the alternatives.",
        "lede": "Finance for the period in which you own both homes, planned from the exit backwards.",
        "intro": [
            "A bridging loan funds a purchase before your existing home is sold. For a time you carry both debts. When the sale settles, the proceeds reduce the loan to what remains.",
            "The question is what happens if the sale takes longer or brings less than expected. We test that before anything else.",
        ],
        "scenarios": [
            ("The right home appears first", "You want to commit to a purchase without making it conditional on selling."),
            ("Settlement dates do not align", "Both contracts are signed, but the purchase settles weeks or months before the sale."),
            ("Building while you stay put", "You remain in the current home during construction and sell once the new one is complete."),
            ("Downsizing", "Buying a smaller home first, where the sale is expected to clear most or all of the debt."),
        ],
        "considerations": [
            ("Peak debt", "The most you will owe: the existing loan, the new purchase and costs. Lenders test it against the combined value of both properties."),
            ("End debt", "What remains after the sale. You need to be able to service it on normal terms."),
            ("Interest", "Interest is often added to the loan during the bridging period. That eases cash flow and increases the final debt."),
            ("Time limit", "Bridging periods are short, commonly six months for an existing home and up to twelve where you are building. Terms vary by lender."),
            ("Sale price", "Lenders usually discount the expected price. We do the same when testing whether the plan holds."),
        ],
        "documents": ["Identification and income evidence for each borrower", "Statements for your existing home loan", "The contract of sale for the purchase", "The sale contract or agency agreement for your current home", "A recent rates notice for the current property"],
        "faqs": [
            ("Is a bridging loan more expensive?", "Usually. The rate can be higher than a standard home loan, and you pay interest on two properties for a period."),
            ("What if my home does not sell in time?", "You may need to reduce the price, seek an extension or refinance, and the lender may charge a higher rate. That is why we plan with a conservative price and a time buffer."),
            ("What are the alternatives?", "A longer settlement, a deposit bond, using existing equity for the deposit, or selling first and renting for a time. Each may cost less than bridging."),
        ],
        "related": ["home-loans", "refinancing", "private-lending"],
    },
    {
        "slug": "development-finance", "parent": "construction-finance", "calc": "construction-interest-calculator",
        "name": "Property development finance", "short": "Development finance", "enquiry": "Construction finance",
        "title": "Property Development Finance for Small Projects",
        "blurb": "Site acquisition, construction and residual stock funding for townhouse and small multi-dwelling projects.",
        "tags": ["Townhouses", "Site acquisition", "Residual stock"],
        "meta": "Development finance for duplex, townhouse and small multi-dwelling projects: how lenders size a facility, presales, equity and the exit.",
        "lede": "Funding for townhouse and small multi-dwelling projects, from site to sale.",
        "intro": [
            "A development facility is assessed on the project before the borrower's salary: land, approvals, build cost, end values and the way the debt will be repaid. A bank, a non-bank lender and a private fund will each see a different level of risk in the same feasibility.",
            "We review the feasibility, prepare the credit submission and approach lenders suited to the size and stage of the project.",
        ],
        "scenarios": [
            ("Site acquisition", "Finance for a site with or without development approval. Lenders generally advance less before approval is in place."),
            ("Construction", "Progress draws against a building contract, usually certified by a quantity surveyor."),
            ("Refinance during approval", "Moving out of a land loan that is due before construction finance is ready."),
            ("Residual stock", "A facility against completed, unsold dwellings, so that you can repay the construction lender without discounting."),
        ],
        "considerations": [
            ("Cost and end value", "Lenders limit the loan against total development cost and against gross realisation value. The lower of the two sets the facility."),
            ("Equity", "Your contribution can be cash or land value. The lender decides how much uplift in the land it will recognise."),
            ("Presales", "Many banks ask for presales. Some non-bank lenders need fewer or none, and charge more for the additional risk."),
            ("Builder and contract", "The builder's record, financial position and insurance are assessed with the contract. A fixed price is generally expected."),
            ("Exit", "Sale, refinance or a mix. We test it against slower sales and lower prices."),
        ],
        "documents": ["Project feasibility", "Development approval and plans, or the status of the application", "Building contract or tender, and the builder's details", "Contract of sale or title for the site", "Statement of assets and liabilities for each guarantor", "A summary of previous projects", "Company and trust documents"],
        "faqs": [
            ("How many dwellings count as a development?", "It varies. Some lenders finance two dwellings, and occasionally up to four, under residential construction policy. Beyond that, a project is usually assessed as commercial development finance."),
            ("Can I get finance without presales?", "Sometimes, usually from a non-bank or private lender, with a higher price and often a lower lending ratio."),
            ("Do I need development experience?", "It helps. A first project may still be considered where the builder and consultants are experienced and there is enough equity."),
        ],
        "note": "Lending wholly or predominantly for business purposes is generally not regulated by the National Consumer Credit Protection Act, so some consumer protections do not apply to it.",
        "related": ["construction-finance", "private-lending", "commercial-lending"],
    },
    {
        "slug": "private-lending", "parent": "commercial-lending", "calc": "commercial-serviceability-calculator",
        "name": "Private and non-bank lending", "short": "Private lending", "enquiry": "Commercial and business lending",
        "title": "Private Lending and Non-Bank Business Loans",
        "blurb": "Short-term, property-secured business finance where bank timing or policy does not fit.",
        "tags": ["Short term", "Property secured", "Exit first"],
        "meta": "Private and non-bank business lending secured by property: when it is suitable, what it costs beyond the rate, first and second mortgages, and the exit.",
        "lede": "Short-term, property-secured business finance, considered only with a credible exit.",
        "intro": [
            "Private lenders assess the security and the exit more than the borrower's history. They can move quickly and accept situations that a bank will not. In return, the cost is higher and the term is short.",
            "We set out the total cost, including fees and what happens at the end of the term, before you commit. If a bank or non-bank facility is realistic, we say so.",
        ],
        "scenarios": [
            ("Time-critical settlement", "A business purchase or settlement that a bank cannot complete in time."),
            ("A facility that has fallen due", "Time to complete a sale or refinance, where the reason for the delay is understood and can be resolved."),
            ("Capital for a business purpose", "Raising funds against property for stock, a tax liability or an acquisition."),
            ("Second mortgages", "Borrowing behind an existing loan, subject to the first lender's position and usually at a higher cost."),
        ],
        "considerations": [
            ("Total cost", "Interest, establishment, legal and valuation fees, and sometimes a minimum interest period. We compare total cost over the expected term."),
            ("Exit", "Sale, refinance or a known receipt, with evidence. Without one, we do not recommend the loan."),
            ("Default terms", "Higher rates apply if the loan runs past its term. Your solicitor should explain these before you sign."),
            ("Security", "Location, type and saleability of the property set the lending ratio. The property is at risk if the loan is not repaid."),
        ],
        "documents": ["Identification for borrowers, directors and guarantors", "Details of the property offered as security", "Statements for loans already secured on it", "A written explanation of the business purpose", "Evidence of the exit", "Company and trust documents"],
        "faqs": [
            ("How quickly can a private loan settle?", "Some settle within days and others take several weeks. It depends on the valuation, the title and how quickly legal documents are completed."),
            ("Is private lending regulated?", "Loans wholly or predominantly for business purposes are generally outside the National Consumer Credit Protection Act. Loans for personal purposes are regulated, and the consumer protections apply."),
            ("Can I use my home as security?", "It is possible for a business loan, but your home is then at risk if the business cannot repay. Take independent legal advice first."),
        ],
        "note": "Lending wholly or predominantly for business purposes is generally not regulated by the National Consumer Credit Protection Act, so some consumer protections do not apply to it.",
        "related": ["commercial-lending", "development-finance", "bridging-loans"],
    },
    {
        "slug": "tradie-vehicle-equipment-finance", "parent": "asset-finance", "calc": "asset-finance-calculator",
        "name": "Vehicle and equipment finance for trades", "short": "Finance for trades", "enquiry": "Asset finance",
        "title": "Ute, Truck and Equipment Finance for Tradies",
        "blurb": "Utes, vans, trucks, trailers and tools for sole traders and trade businesses.",
        "tags": ["Utes and vans", "Trucks and trailers", "Tools and plant"],
        "meta": "Ute, van, truck and equipment finance for tradies and trade businesses: documents, new ABNs, balloons, private sales and the $20,000 write-off.",
        "lede": "Utes, vans, trucks and equipment, financed on terms that suit the working life of the asset.",
        "intro": [
            "For a trade business, the vehicle is what earns the income. Financing it keeps cash in the business for wages, materials and tax, and the asset itself is usually the main security.",
            "We arrange finance for sole traders, partnerships and companies across Australia, by phone and online, so there is no need to leave the site.",
        ],
        "scenarios": [
            ("Replacing a ute or van", "From a dealer or a private seller, including the tray, canopy and racking where the lender allows."),
            ("Trucks, trailers and plant", "Tippers, excavators, skid steers and trailers, new or used."),
            ("Tools and workshop equipment", "Welders, compressors, hoists and similar equipment, often grouped into one agreement."),
            ("Adding a crew", "A second or third vehicle, with repayments checked against the work that will pay for it."),
        ],
        "considerations": [
            ("Time in business", "Lenders look at how long the ABN has been active and whether you are registered for GST. Newer businesses have fewer options."),
            ("Property", "Owning property, or having a clean record on an earlier vehicle loan, often reduces the paperwork required."),
            ("Balloon", "A balloon lowers the repayments and leaves a lump sum at the end. Set it no higher than the asset is likely to be worth."),
            ("Tax", "Eligible small businesses can claim an immediate deduction for assets costing less than $20,000 each. Most vehicles cost more and are depreciated. Your accountant can confirm what applies."),
        ],
        "documents": ["Driver licence", "Your ABN and GST registration details", "The dealer's invoice, or the seller's details for a private sale", "Business bank statements", "Tax returns or financial statements, for larger amounts"],
        "faqs": [
            ("Can I get a ute loan with a new ABN?", "Sometimes. A deposit, property ownership or earlier experience in the trade can help. The choice of lender is smaller and the cost may be higher."),
            ("Can I finance a ute from a private seller?", "Usually. The lender checks ownership and any money owing on the vehicle, and may ask for an inspection."),
            ("Does the vehicle need to be used only for work?", "Business finance generally requires predominantly business use. If it is mostly private, a consumer car loan applies instead."),
        ],
        "sources": [S_IAWO],
        "related": ["asset-finance", "self-employed-home-loans", "commercial-lending"],
    },
]

LOCATIONS = [
    {
        "slug": "mortgage-broker-perth", "name": "Perth and Western Australia", "short": "Perth and WA", "calc": "stamp-duty-calculator",
        "title": "Mortgage Broker for Perth and Western Australia",
        "h1": "Mortgage broking for Perth and Western Australia.",
        "blurb": "First homes, investment and construction lending in WA, arranged by phone and video.",
        "tags": ["By phone and video", "First home rate of duty", "Regional WA"],
        "meta": "Mortgage broking for Perth and regional WA by phone and video: first home owner rate of duty from May 2026, scheme price caps and WA contract points.",
        "lede": "We are based in Sydney and act for WA clients by phone and video, at times that suit Perth.",
        "intro": [
            "Most of what a broker does can be done without a meeting room: reviewing your position, comparing lenders, lodging the application and managing the valuation. Documents are signed electronically where the lender permits.",
            "What does change in Western Australia is the duty, the contract and the way some lenders treat regional property. Those are the points below.",
        ],
        "sections": [
            ("First home buyer duty in WA", [
                "For transactions on or after 7 May 2026, eligible first home buyers pay no duty on a new or established home valued up to $600,000. Between $600,001 and $800,000, duty is $16.15 for each $100 above $600,000. Above $800,000, the general rate applies.",
                "For vacant land, no duty is payable up to $450,000, with a concession up to $550,000.",
                "The First Home Owner Grant is up to $10,000 for a new home. The value cap is $800,000 south of the 26th parallel, which includes Perth, and $1,000,000 north of it."]),
            ("5% Deposit Scheme caps", [
                "Under the Australian Government 5% Deposit Scheme, the price cap is $850,000 in Perth and $600,000 in other parts of the state. The home must be at or below the cap on both price and valuation."]),
            ("The contract and settlement", [
                "Homes in WA are commonly bought by offer and acceptance, and there is no general cooling-off period. If you need finance, the finance condition and its date should be in the offer. Speak to us before you sign so that the date is realistic.",
                "Settlement is usually handled by a licensed settlement agent."]),
            ("Regional WA", [
                "Some lenders reduce the lending ratio, or do not lend at all, in towns that depend on one industry. Policy is set by postcode and changes. We check the postcode before you pay for a valuation."]),
        ],
        "faqs": [
            ("Do you have an office in Perth?", "No. Our office is in Sydney. We act for WA clients by phone and video."),
            ("How does the time difference work?", "Perth is two hours behind Sydney, or three during daylight saving in New South Wales. Our 6.00pm close is 4.00pm in Perth in winter and 3.00pm in summer."),
            ("Can you help with an investment property in WA if I live elsewhere?", "Yes. The lender's assessment is based on your income and the property. WA duty applies because the property is there."),
        ],
        "sources": [S_WA, S_WAG, S_FHB],
        "related": ["first-home-buyers", "investment-lending", "construction-finance"],
    },
    {
        "slug": "mortgage-broker-adelaide", "name": "Adelaide and South Australia", "short": "Adelaide and SA", "calc": "stamp-duty-calculator",
        "title": "Mortgage Broker for Adelaide and South Australia",
        "h1": "Mortgage broking for Adelaide and South Australia.",
        "blurb": "Home, investment and construction lending in SA, arranged by phone and video.",
        "tags": ["By phone and video", "New home relief", "Regional SA"],
        "meta": "Mortgage broking for Adelaide and regional SA by phone and video: stamp duty relief on new homes, the First Home Owner Grant and scheme price caps.",
        "lede": "We are based in Sydney and act for South Australian clients by phone and video.",
        "intro": [
            "South Australia supports new homes more generously than existing ones. For a first home buyer, that difference can matter more to the cash required than the choice of lender.",
            "We work out both versions, new and established, so that you can compare them before you commit.",
        ],
        "sections": [
            ("First home buyer relief in SA", [
                "Eligible first home buyers can receive relief from stamp duty on a new home, or on vacant land where they will build. For contracts entered into on or after 6 June 2024, there is no property value cap.",
                "The relief does not extend to established homes, so an established home generally attracts the full rate.",
                "The First Home Owner Grant of up to $15,000 is a separate application and is also limited to new homes. Eligibility conditions apply to both."]),
            ("5% Deposit Scheme caps", [
                "Under the Australian Government 5% Deposit Scheme, the price cap is $900,000 in Adelaide and $500,000 in other parts of the state. The scheme covers established homes as well as new ones."]),
            ("The contract and settlement", [
                "A seller must give the buyer a disclosure statement known as a Form 1. The usual cooling-off period is two clear business days, and it does not apply to a purchase at auction. Your conveyancer will confirm the dates.",
                "Two days is not enough time to arrange finance from the beginning. Have a pre-approval in place, or a finance condition in the contract."]),
            ("Building in SA", [
                "Where land and building are separate contracts, the loan usually settles on the land first and is then drawn in stages. We line up both parts at the outset so that the land is not settled without the build being funded."]),
        ],
        "faqs": [
            ("Do you have an office in Adelaide?", "No. Our office is in Sydney. We act for South Australian clients by phone and video."),
            ("Do first home buyers pay stamp duty on an established home in SA?", "Generally yes. The first home buyer relief applies to new homes and to vacant land on which you will build."),
            ("Do you arrange loans in regional South Australia?", "Yes. Some lenders apply lower lending ratios in smaller towns, so we check the postcode and property type first."),
        ],
        "sources": [S_SA, S_SAG, S_FHB],
        "related": ["first-home-buyers", "construction-finance", "refinancing"],
    },
    {
        "slug": "mortgage-broker-regional-nsw", "name": "Regional New South Wales", "short": "Regional NSW", "calc": "stamp-duty-calculator",
        "title": "Mortgage Broker for Regional NSW",
        "h1": "Mortgage broking for regional New South Wales.",
        "blurb": "Home, rural residential and business lending outside Sydney, arranged by phone and video.",
        "tags": ["By phone and video", "Rural residential", "Trade businesses"],
        "meta": "Mortgage broking for regional NSW by phone and video: which price cap applies to your area, first home duty concessions, acreage and local valuations.",
        "lede": "For buyers, owners and businesses outside Sydney, where the property often matters as much as the borrower.",
        "intro": [
            "Regional lending raises questions that a city purchase does not: how much land a lender will count, how far the valuer has to travel, and how readily the property could be resold.",
            "We check lender policy on the property and the postcode at the beginning, so that you do not learn of a restriction after the valuation.",
        ],
        "sections": [
            ("Which price cap applies", [
                "Under the Australian Government 5% Deposit Scheme, New South Wales has two caps. Sydney and the listed regional centres have a cap of $1,500,000. Other areas have a cap of $800,000.",
                "The listed centres are the Central Coast, Coffs Harbour and Grafton, the Illawarra, the Mid North Coast, Richmond and Tweed, and Newcastle and Lake Macquarie. Check the postcode, because neighbouring towns can fall on either side of the line."]),
            ("First home buyer duty in NSW", [
                "Under the First Home Buyers Assistance Scheme, eligible buyers pay no transfer duty on a home valued up to $800,000, with a concession up to $1,000,000. For vacant land, the thresholds are $350,000 and $450,000.",
                "A separate $10,000 grant applies to eligible new homes: up to $600,000 for a newly built home, and up to $750,000 for a home and land package."]),
            ("Acreage and rural residential", [
                "Many lenders treat a home on a few hectares as ordinary residential property. On larger holdings, they may limit the area they count, reduce the lending ratio or treat it as a rural loan. Zoning and any income from the land also matter."]),
            ("Contracts in NSW", [
                "A residential contract usually carries a five business day cooling-off period, which does not apply at auction and can be waived with a certificate from the buyer's solicitor or conveyancer. Finance should be settled before you waive it."]),
        ],
        "faqs": [
            ("Do you travel to regional clients?", "We work by phone and video. Your solicitor or conveyancer can be local, and valuers are appointed by the lender."),
            ("Will a lender finance a property on acreage?", "Often. The size of the land, zoning, access and services all affect which lenders will consider it and at what lending ratio."),
            ("Can you finance vehicles and equipment for a regional business?", "Yes. We arrange vehicle and equipment finance across Australia, including for sole traders."),
        ],
        "sources": [S_NSW, S_NSWG, S_FHB],
        "related": ["first-home-buyers", "tradie-vehicle-equipment-finance", "refinancing"],
    },
]

GUIDES = [
    {
        "slug": "smsf-borrowing-rules-2026", "image": "smsf-lending", "alt_topic": "SMSF",
        "name": "SMSF borrowing rules from 10 August 2026", "short": "SMSF borrowing rules, 2026",
        "title": "SMSF Borrowing Rules From 10 August 2026",
        "blurb": "New SMSF property loans are now limited to business real property. What changed, and what did not.",
        "meta": "From 10 August 2026 an SMSF can only borrow to buy real property that is business real property. What changed, existing loans and refinancing.",
        "lede": "New borrowing by a self-managed super fund to buy property is now limited to business real property.",
        "sections": [
            ("What changed", ["A self-managed super fund can borrow only in limited ways. The main one is a limited recourse borrowing arrangement, often shortened to LRBA.", "For arrangements entered into on or after 10 August 2026 to buy real property, the property must be business real property. In general, that means land and buildings used wholly and exclusively in a business. An ordinary residential investment property does not meet that test."]),
            ("Loans that are not affected", ["The change does not apply to an arrangement entered into before 10 August 2026. It also does not apply where the fund exchanged a binding contract before that date, even if finance or settlement came later."]),
            ("Refinancing an existing SMSF loan", ["The ATO has confirmed that a fund can maintain or refinance an arrangement entered into before 10 August 2026. It describes refinancing as a new loan contract for the same asset, with the same lender or a new one.", "Take advice before changing anything else at the same time, such as the amount or the asset."]),
            ("Business premises", ["A fund can still borrow to buy premises used in a business, including premises leased to a member's own business where superannuation law allows. The property must meet the test when the arrangement begins and for as long as it continues.", "A property does not fail the test only because the owner is looking for a new tenant. If the owner gives up on leasing it, it can."]),
            ("Residential property without borrowing", ["A fund may still invest in residential property without borrowing, provided it meets the other superannuation rules. Whether that is suitable is a question for your licensed financial adviser."]),
        ],
        "faqs": [
            ("Can an SMSF still borrow to buy a house?", "Not for an ordinary residential investment under an arrangement entered into on or after 10 August 2026. The property must be business real property, unless a binding contract was exchanged before that date."),
            ("Can I refinance my SMSF's residential property loan?", "The ATO states that an arrangement entered into before 10 August 2026 can be refinanced. Lender appetite varies, so we check policy first."),
        ],
        "sources": [S_ATO], "related": ["smsf-lending", "commercial-lending", "refinancing"],
    },
    {
        "slug": "debt-to-income-limits", "image": "investment-lending",
        "name": "Debt-to-income limits on home loans", "short": "Debt-to-income limits",
        "title": "Debt-to-Income Limits on Home Loans Explained",
        "blurb": "How the six times income limit and the 3 point buffer affect what a bank will lend.",
        "meta": "How APRA's debt-to-income limit works, what counts as six times income, which loans are excluded, and how the 3 point buffer affects borrowing.",
        "lede": "Two settings shape what a bank will lend: a limit on high debt-to-income loans, and a repayment buffer.",
        "sections": [
            ("What the ratio measures", ["Your debt-to-income ratio is your total debt divided by your gross annual income. Someone with an income of $150,000 and debts of $900,000 has a ratio of six.", "Total debt generally includes existing home and investment loans, not only the new one."]),
            ("The limit", ["Since 1 February 2026, APRA has allowed each bank to write up to 20% of its new mortgage lending at six times income or more. The limit is applied separately to owner-occupier and investor lending.", "It applies to the bank's lending as a whole. It is not a ban on an individual borrower, but a bank close to its limit may become more selective."]),
            ("What is excluded", ["APRA's limit excludes bridging loans for owner-occupiers, and loans to buy or build new dwellings. It applies to banks and other authorised deposit-taking institutions."]),
            ("The repayment buffer", ["Banks are also expected to test whether you could meet repayments at a rate at least 3 percentage points above the loan rate. APRA kept that buffer unchanged in November 2026.", "For many borrowers, the buffer sets the maximum before the ratio does."]),
            ("What you can do", ["Close credit cards you do not use, review small debts, and confirm which income a lender will count. For investors, the order in which loans are placed can also matter."]),
        ],
        "faqs": [
            ("Can I borrow more than six times my income?", "Possibly. Banks can still write a share of loans at that level, and you must also pass the serviceability test. Borrowing at a high multiple carries more risk if rates rise or income falls."),
            ("Does the limit apply to non-bank lenders?", "APRA's limit applies to authorised deposit-taking institutions. Non-bank lenders set their own policy and must still lend responsibly for consumer loans."),
        ],
        "sources": [S_APRA, S_APRA2], "related": ["borrowing-power-calculator", "investment-lending", "home-loans"],
    },
    {
        "slug": "lenders-mortgage-insurance", "image": "home-loans",
        "name": "Lenders mortgage insurance", "short": "Lenders mortgage insurance",
        "title": "Lenders Mortgage Insurance: Cost and How to Avoid It",
        "blurb": "Who it protects, when it applies, and the ways a buyer can avoid or reduce it.",
        "meta": "What lenders mortgage insurance is, who it protects, when it applies, how the premium is set and paid, and the ways to avoid or reduce it.",
        "lede": "You pay the premium. The lender receives the protection.",
        "sections": [
            ("What it covers", ["Lenders mortgage insurance protects the lender if a loan is not repaid and the sale of the property does not cover the debt. It does not protect you. The insurer may seek to recover a shortfall from the borrower.", "It is different from mortgage protection insurance, which is optional cover for you."]),
            ("When it applies", ["It usually applies when you borrow more than 80% of the property's value. The lender uses its own valuation. If that comes in below the price, the ratio rises and insurance may apply unexpectedly."]),
            ("What it costs", ["The premium depends on the loan amount, the lending ratio and the insurer. It rises steeply as the deposit falls. It is a one-off cost that is usually added to the loan, so you also pay interest on it."]),
            ("Ways to avoid or reduce it", ["A 20% deposit is the simplest way. Others include an eligible purchase under the Australian Government 5% Deposit Scheme, a family guarantee, or a waiver that some lenders offer to certain professions.", "A slightly larger deposit can also move you into a lower premium band."]),
            ("When paying it may be reasonable", ["Saving a larger deposit takes time, and prices and rents can move in the meantime. For some buyers, the premium is an acceptable cost of buying sooner. For others, waiting is sounder. We show both figures so that you can decide."]),
        ],
        "faqs": [
            ("Can I get the premium back if I refinance?", "Usually not. The cover does not transfer to a new lender, and a new premium may apply if you still owe more than 80% of the value. Some policies allow a partial refund within a short period."),
            ("Is lenders mortgage insurance tax deductible?", "That depends on how the property is used. Ask your accountant."),
        ],
        "sources": [S_FHB2], "related": ["first-home-buyers", "home-loans", "refinancing"],
    },
    {
        "slug": "cross-collateralisation", "image": "about",
        "name": "Cross-collateralisation", "short": "Cross-collateralisation",
        "title": "Cross-Collateralisation: Risks and Alternatives",
        "blurb": "What happens when one lender holds several properties as security, and how to separate them.",
        "meta": "Cross-collateralisation explained for property investors: how linked securities work, what they cost you later, and how to separate them.",
        "lede": "Using two properties to secure one loan is simple on the way in. The difficulty comes later.",
        "sections": [
            ("What it means", ["Loans are cross-collateralised when more than one property secures the same debt. It often happens when equity in one property is used to buy another with the same bank."]),
            ("Why it is offered", ["It can remove the need for a cash deposit, and it is a single application. For someone who will never sell or move, it may cause no difficulty."]),
            ("Where it causes problems", ["When you sell, the lender revalues what remains and can require some or all of the proceeds to reduce debt. When you refinance one property, you may have to move them all. If one property falls in value, it can reduce the equity available in the others."]),
            ("The alternative", ["Each property has its own loan. To use equity, you take a separate loan against the first property and use it for the deposit on the second. The second lender holds only the second property.", "The total debt can be the same. What differs is which lender controls which security."]),
            ("Separating existing loans", ["It is often possible, by asking the lender to restructure or by refinancing part of the portfolio. Each property has to support its own debt at current value. We compare the cost with the flexibility gained."]),
        ],
        "faqs": [
            ("How do I know if my loans are cross-collateralised?", "Look at the security section of each loan contract. If it lists more than one property, they are linked. We can review the contracts with you."),
            ("Is it always a bad idea?", "No. It can suit a simple position with no plan to sell. The point is to choose it deliberately."),
        ],
        "related": ["investment-lending", "refinancing", "equity-calculator"],
    },
    {
        "slug": "construction-loan-progress-payments", "image": "construction-finance",
        "name": "Construction loan progress payments", "short": "Progress payments",
        "title": "Construction Loan Progress Payments Explained",
        "blurb": "How a building loan is drawn at each stage, and what you pay along the way.",
        "meta": "How construction loan progress payments work: the usual stages from deposit to completion, who approves each draw, interest and variations.",
        "lede": "A building loan is paid out in stages. Knowing the order prevents most of the surprises.",
        "sections": [
            ("The order of funds", ["Lenders usually expect your own contribution to be spent first. After that, the loan pays each stage as the builder completes it."]),
            ("The usual stages", ["Most contracts follow a similar pattern: deposit, slab or base, frame, lock-up, fixing or fit-out, then practical completion. The percentages are set in the contract, and state law limits the deposit a builder can ask for.", "Be careful with a contract that asks for large payments early. Lenders may refuse a schedule that runs ahead of the value of the work."]),
            ("How a payment is made", ["The builder issues an invoice for the completed stage. You check the work and sign a drawdown request. The lender may send a valuer, then pays the builder. Allow several business days, and check how that compares with the payment terms in your contract."]),
            ("Interest during the build", ["You generally pay interest only on the amount drawn. Repayments begin small and grow with each stage, often while you are also paying rent or another loan. Our construction interest calculator shows the pattern."]),
            ("Variations and delays", ["Changes after approval usually come from your own money unless the lender agrees otherwise. Keep a contingency. If the build may run past the lender's time limit, tell us early."]),
        ],
        "faqs": [
            ("Do I pay the full repayment during construction?", "Generally no. Most lenders charge interest only on the amount drawn, then move to the agreed repayments after the final payment."),
            ("Who checks the work before each payment?", "The lender may inspect some stages, but only to protect its own position. Consider engaging an independent building inspector for yours."),
        ],
        "related": ["construction-finance", "construction-interest-calculator", "development-finance"],
    },
    {
        "slug": "cost-of-refinancing", "image": "refinancing",
        "name": "The cost of refinancing", "short": "Cost of refinancing",
        "title": "The Cost of Refinancing a Home Loan",
        "blurb": "Every cost of changing lender, and how to work out the break-even point.",
        "meta": "What it costs to refinance a home loan: discharge, registration, valuation and break costs, mortgage insurance, and the break-even point.",
        "lede": "A lower rate is only a saving once it has paid for the move.",
        "sections": [
            ("Costs of leaving", ["Your current lender charges a discharge fee. If the loan is fixed, there may also be a break cost, which depends on market rates and the time left. Ask for the figure in writing, because it changes."]),
            ("Costs of arriving", ["The new lender may charge application, valuation and settlement fees, though some are waived. The state charges to register the discharge and the new mortgage. If you owe more than 80% of the value, lenders mortgage insurance may apply again."]),
            ("The break-even point", ["Divide the total cost by the monthly saving. If moving costs $1,200 and saves $100 a month, you are ahead after twelve months. Those figures are an example only. If you may sell or refinance before then, moving is unlikely to be worthwhile."]),
            ("The loan term", ["Moving a loan with 22 years left into a new 30-year term lowers the repayment and can still cost more in total. Compare on the same remaining term, or keep repayments at the previous level."]),
            ("Ask your current lender first", ["A request for a lower rate costs nothing. We include your current lender's best offer in the comparison, and sometimes the recommendation is to stay."]),
        ],
        "faqs": [
            ("Is a cashback offer worth taking?", "Treat it as a reduction in cost, not a reason to move. A higher rate can outweigh it within a year or two."),
            ("How often should I review my loan?", "Once a year is reasonable, and whenever a fixed or interest-only period is due to end."),
        ],
        "related": ["refinancing", "refinance-calculator", "cross-collateralisation"],
    },
]

# Photographs: page -> what the picture shows. Files are src/assets/photo/<name>-640.webp and -1200.webp.
PHOTOS = {
    "investment-lending": "A row of terrace house facades in evening light",
    "construction-finance": "The timber frame of a new house in early light",
    "smsf-lending": "A small brick commercial building with a dark green door",
    "refinancing": "Folded sheets of ivory paper beneath a brass rule",
    "home-loans": "A dark green front door with a brass knob and sandstone step",
    "commercial-lending": "A stone and glass office facade seen from below",
    "asset-finance": "A polished hydraulic cylinder and brass fittings on machinery",
    "first-home-buyers": "A brass key resting on a sandstone windowsill",
    "self-employed-home-loans": "A timber workbench with drawing paper and brass dividers",
    "bridging-loans": "A sandstone arch bridge reflected in still water",
    "development-finance": "A row of new townhouses nearing completion",
    "private-lending": "Tall bronze doors set in dark green marble",
    "tradie-vehicle-equipment-finance": "The tray of a work ute in a workshop doorway at dawn",
    "mortgage-broker-perth": "A pale limestone colonnade in hard western light",
    "mortgage-broker-adelaide": "A bluestone house with an iron lace verandah",
    "mortgage-broker-regional-nsw": "A brick commercial building on a quiet country street",
    "guides": "A dark timber library wall lined with ledgers",
    "about": "Sandstone columns in evening light",
}

# Page headings that differ from the short name used in menus and breadcrumbs.
HEADINGS = {
    "investment-lending": "Investment property and portfolio loans",
    "construction-finance": "Construction loans and finance",
    "smsf-lending": "SMSF loans for business property",
    "refinancing": "Home loan refinancing and restructure",
    "commercial-lending": "Commercial property and business loans",
    "asset-finance": "Asset, vehicle and equipment finance",
    "first-home-buyers": "First home buyer loans",
    "mortgage-broker-perth": "Mortgage broker for Perth and Western Australia.",
    "mortgage-broker-adelaide": "Mortgage broker for Adelaide and South Australia.",
    "mortgage-broker-regional-nsw": "Mortgage broker for regional New South Wales.",
    "lenders-mortgage-insurance": "Lenders mortgage insurance: what it costs and how to avoid it",
    "cross-collateralisation": "Cross-collateralisation: risks and alternatives",
    "cost-of-refinancing": "The cost of refinancing a home loan",
}

# The short answer at the top of each guide. Every point is explained further down the same page.
IN_SHORT = {
    "smsf-borrowing-rules-2026": ["From 10 August 2026, new SMSF borrowing to buy real property is limited to business real property.",
                                  "Arrangements entered into before that date are not affected, and they can be refinanced.",
                                  "A fund can still borrow to buy business premises that meet the test."],
    "debt-to-income-limits": ["Your ratio is total debt divided by gross annual income.",
                              "Each bank can write up to 20% of new mortgage lending at six times income or more. It is a limit on the bank, not a ban on you.",
                              "Banks also test repayments at 3 percentage points above the loan rate."],
    "lenders-mortgage-insurance": ["It protects the lender, not you, and you pay the premium.",
                                   "It usually applies when you borrow more than 80% of the property's value.",
                                   "A larger deposit, the 5% Deposit Scheme, a family guarantee or a lender's waiver can avoid it."],
    "cross-collateralisation": ["More than one property secures the same debt.",
                                "It can make selling or refinancing one property harder later.",
                                "The usual alternative is a separate loan for each property."],
    "construction-loan-progress-payments": ["The loan is paid to the builder in stages, after your own contribution.",
                                            "You approve each stage before the lender pays it.",
                                            "You generally pay interest only on what has been drawn."],
    "cost-of-refinancing": ["Expect a discharge fee, government registration fees and possibly fees from the new lender.",
                            "Divide the total cost by the monthly saving to find the break-even point.",
                            "Compare both loans over the same remaining term."],
}
