"""The calculators: what each one asks, what it shows, and the assumptions printed under it.

The arithmetic is in src/calc.js. The figures that change over time (duty tables, tax rates,
the lending buffer) are at the top of that file with their sources. Review them each July.
"""
import html

DUTY_CHECKED = "December 2026"

GROUPS = [
    ("buy", "Before you buy", "Work out the budget first."),
    ("own", "Managing a loan", "Test a change before you make it."),
    ("pro", "Investors and specialist lending", "Figures for the lending we are asked about most."),
]


def F(k, label, val="", kind="money", full=False, after="", opts=None, hint=None):
    """One input. kind: money, num (with a unit after it) or sel (a list of choices)."""
    fid = f"c-{k}"
    cls = "field field--full" if full else "field"
    note = f'<p class="hint">{html.escape(hint)}</p>' if hint else ""
    if kind == "sel":
        o = "".join(f'<option value="{v}"{" selected" if str(v) == str(val) else ""}>{html.escape(n)}</option>' for v, n in opts)
        ctl = f'<select id="{fid}" data-k="{k}">{o}</select>'
    elif kind == "money":
        ctl = f'<div class="affix"><span aria-hidden="true">$</span><input id="{fid}" data-k="{k}" data-money type="text" inputmode="numeric" autocomplete="off" value="{val}"></div>'
    else:
        ctl = f'<div class="affix"><input id="{fid}" data-k="{k}" type="text" inputmode="decimal" autocomplete="off" value="{val}"><span class="after" aria-hidden="true">{after}</span></div>'
    return f'<div class="{cls}"><label for="{fid}">{html.escape(label)}</label>{ctl}{note}</div>'


def panel(key, fields, label, rows, extra=""):
    """The two halves of a calculator: the inputs, and the result card that calc.js fills in."""
    dl = "".join(f'<div><dt>{html.escape(a)}</dt><dd data-o="{k}">&ndash;</dd></div>' for k, a in rows)
    return f'''<div class="calc__panel" data-calc="{key}" style="margin-top:0">
      <div class="calc__inputs">
        <p class="sample">Example figures shown. Replace them with your own.</p>
        {"".join(fields)}
      </div>
      <div class="result" aria-live="polite">
        <p class="label">{html.escape(label)}</p>
        <strong class="result__figure" data-o="fig">&ndash;</strong>
        <span class="result__unit" data-o="unit"></span>
        <p class="result__msg" data-o="msg" hidden></p>{extra}
        <dl>{dl}</dl>
        <a class="btn btn--gold result__cta" href="contact.html#enquiry" data-note>Send these figures with an enquiry</a>
      </div>
    </div>'''


RATE = dict(kind="num", after="% p.a.")
YEARS = dict(kind="num", after="years")
STATES = [("NSW", "New South Wales"), ("VIC", "Victoria"), ("QLD", "Queensland"), ("WA", "Western Australia"),
          ("SA", "South Australia"), ("TAS", "Tasmania"), ("ACT", "Australian Capital Territory"), ("NT", "Northern Territory")]

GENERAL = "Results are estimates for illustration only. They are not a quote, a loan offer or a pre-qualification, and they do not take your objectives, financial situation or needs into account. The terms of any loan are set out in the lender’s credit contract."
RATE_NOTE = "The rate is your own assumption and is not a rate offered by any lender. Estimates assume it stays constant, interest is charged monthly at one twelfth of the annual rate, and no fees or charges apply."

CALCS = [
    dict(
        slug="borrowing-power-calculator", group="buy", name="Borrowing power", tags=["Income", "Expenses", "Buffer"],
        h1="How much could you borrow?",
        lede="An early estimate from income, living costs and existing debts, assessed the way banks are required to assess it.",
        blurb="An estimate of what you may be able to borrow, from income, expenses and existing debts.",
        meta="Borrowing power calculator from Fortress Finances. An indicative estimate from income, expenses and debts, assessed with the 3 point buffer banks apply.",
        html=panel("borrow", [
            F("inc1", "Your income, before tax (a year)", "140,000", full=True),
            F("inc2", "Second applicant’s income (a year)", "0", full=True),
            F("rent", "Rental income (a year)", "0", full=True, hint="Lenders usually count about 80% of rent."),
            F("exp", "Living expenses (a month)", "4,500"),
            F("debts", "Other loan repayments (a month)", "0"),
            F("cards", "Credit card limits (total)", "10,000", full=True),
            F("rate", "Your assumed rate", "6.50", **RATE),
            F("term", "Loan term", "30", **YEARS),
        ], "Indicative borrowing capacity", [("pay", "Repayment at your assumed rate"), ("net", "Income after tax, a month"), ("commit", "Commitments counted, a month"), ("dti", "Loan as a multiple of income")]),
        terms=["Borrowing power: income tax uses the Australian Taxation Office resident rates for 2026–27 plus the 2% Medicare levy, and ignores tax offsets, the Medicare levy surcharge and study loan repayments. 80% of rental income is counted and taxed with the first applicant’s income. Card limits are counted at 3.8% of the limit each month. Repayments are tested over the term at your assumed rate plus 3 percentage points, the minimum buffer APRA requires banks to apply.",
               "Lenders apply their own income rules, buffers and minimum living-expense benchmarks, which can be higher than the expenses you enter, so an assessed figure may be higher or lower. " + RATE_NOTE],
    ),
    dict(
        slug="stamp-duty-calculator", group="buy", name="Stamp duty and upfront costs", tags=["Transfer duty", "Deposit", "By state"],
        h1="What will it cost to complete?",
        lede="Transfer duty at each state’s published rate, with the deposit and other costs, so you know the funds to have ready.",
        blurb="Transfer duty by state, plus the deposit and other costs you need to complete a purchase.",
        meta="Stamp duty calculator from Fortress Finances. Transfer duty at published state rates, with deposit and upfront costs. Estimates only, assumptions stated.",
        html=panel("duty", [
            F("state", "State or territory", "NSW", kind="sel", opts=STATES, full=True),
            F("price", "Purchase price", "1,200,000", full=True),
            F("use", "Purchased as", "inv", kind="sel", opts=[("home", "A home to live in"), ("inv", "An investment")]),
            F("dep", "Deposit", "20", kind="num", after="% of price"),
            F("other", "Legal, inspections and registration", "4,000", full=True, hint="Your own estimate. Ask your conveyancer for a quote."),
        ], "Transfer duty", [("deposit", "Deposit"), ("funds", "Funds to complete"), ("loan", "Loan required"), ("lvr", "Loan-to-value ratio")]),
        terms=[f"Transfer duty: figures use the rates published by each state or territory revenue office for a residential purchase, as checked in {DUTY_CHECKED}. New South Wales figures apply to agreements from 1 July 2026 to 30 June 2027 and include premium property duty above $3,870,000. “A home to live in” applies Victoria’s principal place of residence rate (purchases up to $550,000) and Queensland’s home concession rate; other states charge the same rate for either use.",
               "Not included: first home buyer, off-the-plan, pensioner and other concessions or exemptions, foreign purchaser surcharges, and government fees to register the transfer and mortgage. The ACT is not calculated because it sets separate rates for owner-occupiers and investors and revises them each July; use the ACT Revenue Office calculator. Funds to complete is the deposit plus duty plus your own estimate of other costs. Rates change, so confirm the amount with your conveyancer or the revenue office before relying on it."],
    ),
    dict(slug="repayment-calculator", group="buy", name="Repayments", tags=["Principal and interest", "Interest only"],
         h1="What would the repayments be?", lede="Repayments at a rate you choose, weekly, fortnightly or monthly, on principal and interest or interest only.",
         blurb="Repayments at a rate you choose, on principal and interest or interest only.",
         meta="Loan repayment calculator from Fortress Finances. Weekly, fortnightly or monthly repayments on principal and interest or interest only. Estimates only.",
         html=None, terms=None),
    dict(
        slug="extra-repayments-calculator", group="own", name="Extra repayments and offset", tags=["Extra repayments", "Lump sum", "Offset"],
        h1="What would paying more save?",
        lede="The interest and time saved by paying extra each month, paying a lump sum, or holding savings in an offset account.",
        blurb="Interest and time saved by paying extra, paying a lump sum or using an offset account.",
        meta="Extra repayments and offset calculator from Fortress Finances. Interest and time saved by extra repayments, a lump sum or an offset balance. Estimates only.",
        html=panel("extra", [
            F("bal", "Loan balance", "750,000", full=True),
            F("rate", "Your assumed rate", "6.50", **RATE),
            F("term", "Remaining term", "30", **YEARS),
            F("extra", "Extra repayment (a month)", "500"),
            F("lump", "Lump sum paid now", "0"),
            F("offset", "Offset account balance", "50,000", full=True, hint="Assumed to stay at this amount."),
        ], "Interest saved", [("pay", "Minimum repayment, a month"), ("time", "Loan repaid in"), ("before", "Interest without changes"), ("after", "Interest with changes")]),
        terms=["Extra repayments and offset: assumes a principal and interest loan with monthly repayments, a minimum repayment that does not reduce after a lump sum, an extra repayment made every month, and an offset balance that stays constant and offsets 100% of interest. Some fixed-rate loans limit extra repayments or charge break costs. " + RATE_NOTE],
    ),
    dict(
        slug="refinance-calculator", group="own", name="Refinance comparison", tags=["Rate change", "Switching costs", "Break-even"],
        h1="Is it worth switching?",
        lede="Your current loan against a new rate, with the cost of switching and how long it takes to recover it.",
        blurb="Your current loan against a new rate, with switching costs and the time to break even.",
        meta="Refinance calculator from Fortress Finances. Compare your current loan with a new rate, including switching costs and break-even. Estimates only.",
        html=panel("refi", [
            F("bal", "Loan balance", "600,000", full=True),
            F("cur", "Current rate", "6.90", **RATE),
            F("new", "New rate to test", "6.20", **RATE),
            F("term", "Remaining term", "25", **YEARS),
            F("cost", "Switching costs", "1,500", full=True, hint="Discharge, application, settlement and legal fees."),
        ], "Indicative repayment saving", [("curpay", "Current repayment, a month"), ("newpay", "New repayment, a month"), ("even", "Switching costs recovered in"), ("total", "Saving over the term, after costs")]),
        terms=["Refinance comparison: both loans are principal and interest with monthly repayments, the same balance and the same remaining term, and each rate stays constant. Both rates are your own assumptions and are not rates offered by any lender. Not included: fixed-rate break costs, lenders mortgage insurance on the new loan, ongoing fees, and any cash rebate. A lower repayment over a longer term can cost more in total."],
    ),
    dict(slug="equity-calculator", group="own", name="Equity position", tags=["Usable equity", "Loan-to-value"],
         h1="How much equity could you use?", lede="An early view of the equity in a property you own, at the lending ratio you choose.",
         blurb="The usable equity in a property you own, at the lending ratio you choose.",
         meta="Equity calculator from Fortress Finances. Indicative usable equity in a property you own at a lending ratio you choose. Estimates only.",
         html=None, terms=None),
    dict(
        slug="investment-property-calculator", group="pro", name="Investment property", tags=["Rental yield", "Cash flow"],
        h1="What does the property return?",
        lede="Rental yield and the before-tax cash flow on a purchase, after loan repayments and running costs.",
        blurb="Rental yield and before-tax cash flow on a purchase, after repayments and running costs.",
        meta="Investment property calculator from Fortress Finances. Gross and net rental yield and before-tax cash flow after repayments and costs. Estimates only.",
        html=panel("invest", [
            F("price", "Purchase price", "900,000", full=True),
            F("rent", "Rent (a week)", "750"),
            F("vac", "Vacancy allowance", "2", kind="num", after="weeks a year"),
            F("loan", "Loan amount", "720,000", full=True),
            F("rate", "Your assumed rate", "6.50", **RATE),
            F("type", "Repayment type", "io", kind="sel", opts=[("io", "Interest only"), ("pi", "Principal and interest, 30 years")]),
            F("costs", "Running costs (a year)", "9,000", full=True, hint="Rates, insurance, strata, management and maintenance."),
        ], "Cash flow before tax", [("gross", "Gross rental yield"), ("netyield", "Net rental yield"), ("income", "Rent received, a year"), ("repay", "Loan repayments, a year")]),
        terms=["Investment property: gross yield is a full year of rent divided by the purchase price. Net yield takes off the vacancy allowance and running costs. Cash flow also takes off loan repayments. Figures are before tax and do not include depreciation, land tax, purchase costs or capital growth. Tax outcomes depend on your circumstances; we do not provide tax advice, so speak to your accountant. " + RATE_NOTE],
    ),
    dict(
        slug="construction-interest-calculator", group="pro", name="Construction interest", tags=["Progress payments", "Interest during the build"],
        h1="What will the build cost to carry?",
        lede="Interest during construction, charged only on what has been drawn as each stage is paid.",
        blurb="Interest during a build, charged on what has been drawn as each stage is paid.",
        meta="Construction loan interest calculator from Fortress Finances. Interest during a build as progress payments are drawn at each stage. Estimates only.",
        html=panel("build", [
            F("land", "Land loan, drawn at the start", "400,000", full=True),
            F("contract", "Building contract financed", "500,000", full=True),
            F("months", "Build time", "10", kind="num", after="months"),
            F("rate", "Your assumed rate", "6.80", **RATE),
        ], "Interest during the build", [("first", "First month"), ("last", "Final month"), ("total", "Loan at completion"), ("after", "Monthly interest after completion")],
            extra='<div class="months" data-months aria-hidden="true"></div><p class="months__cap">Interest each month of the build</p>'),
        terms=["Construction interest: assumes interest-only repayments during the build, charged monthly on the land loan plus the progress payments drawn so far. Progress payments follow a typical six-stage schedule (deposit 5%, base 15%, frame 20%, lock-up 25%, fixing 20%, completion 15%) spread evenly across the build time. Your building contract sets its own stages and builders run early or late, so actual interest will differ. " + RATE_NOTE],
    ),
    dict(
        slug="asset-finance-calculator", group="pro", name="Asset finance", tags=["Vehicles", "Equipment", "Balloon"],
        h1="What would the asset cost each month?",
        lede="Repayments on a vehicle or equipment, with a balloon payment at the end if you want one.",
        blurb="Repayments on a vehicle or equipment, with a balloon payment at the end if you want one.",
        meta="Asset finance calculator from Fortress Finances. Monthly repayments on a vehicle or equipment with a balloon payment. Estimates only, assumptions stated.",
        html=panel("asset", [
            F("price", "Price of the asset", "80,000", full=True),
            F("dep", "Deposit or trade-in", "0", full=True),
            F("rate", "Your assumed rate", "8.50", **RATE),
            F("term", "Term", "5", kind="sel", opts=[(str(y), f"{y} year{'s' if y > 1 else ''}") for y in range(1, 8)]),
            F("balloon", "Balloon at the end", "20", kind="sel", full=True, opts=[("0", "No balloon"), ("10", "10% of the amount financed"), ("20", "20% of the amount financed"), ("30", "30% of the amount financed"), ("40", "40% of the amount financed")]),
        ], "Indicative repayment", [("fin", "Amount financed"), ("bal", "Balloon at the end"), ("int", "Total interest"), ("paid", "Total paid, with the balloon")]),
        terms=["Asset finance: assumes equal monthly repayments made at the end of each month and a balloon paid with the final repayment. GST, stamp duty, registration and lender fees are not included, and the balloon a lender will accept depends on the asset and the term. " + RATE_NOTE],
    ),
    dict(
        slug="commercial-serviceability-calculator", group="pro", name="Commercial serviceability", tags=["Interest cover", "Debt service cover"],
        h1="Does the income cover the debt?",
        lede="Interest cover and debt service cover on a commercial loan, and the largest loan the income supports at the ratio a lender asks for.",
        blurb="Interest cover and debt service cover on a commercial loan, and the loan the income supports.",
        meta="Commercial serviceability calculator from Fortress Finances. Interest cover, debt service cover and the loan your income supports. Estimates only.",
        html=panel("cover", [
            F("income", "Income available for debt (a year)", "300,000", full=True, hint="Net rent, or business earnings before interest, tax and depreciation."),
            F("existing", "Existing debt repayments (a year)", "0", full=True),
            F("loan", "Proposed loan", "1,500,000", full=True),
            F("rate", "Your assumed rate", "7.50", **RATE),
            F("term", "Term", "15", **YEARS),
            F("type", "Repayment type", "pi", kind="sel", opts=[("pi", "Principal and interest"), ("io", "Interest only")]),
            F("target", "Cover a lender may ask for", "1.5", kind="sel", opts=[("1.25", "1.25 times"), ("1.5", "1.5 times"), ("1.75", "1.75 times"), ("2", "2 times")]),
        ], "Cover on these figures", [("icr", "Interest cover"), ("dscr", "Debt service cover"), ("service", "Repayments on this loan, a year"), ("max", "Largest loan at the cover selected")]),
        terms=["Commercial serviceability: interest cover is income divided by a year of interest on the proposed loan plus existing repayments. Debt service cover is income divided by a year of principal and interest repayments on the proposed loan plus existing repayments. The largest loan is worked out on the repayment type you select. Lenders set their own cover ratios, add back or exclude items of income differently, and may test repayments at a higher rate. " + RATE_NOTE],
    ),
]

BY_SLUG = {c["slug"]: c for c in CALCS}

# Search titles for the calculator pages.
CALC_TITLES = {
    "borrowing-power-calculator": "Borrowing Power Calculator: How Much Can You Borrow?",
    "stamp-duty-calculator": "Stamp Duty Calculator by State, With Upfront Costs",
    "repayment-calculator": "Home Loan Repayment Calculator",
    "extra-repayments-calculator": "Extra Repayments and Offset Calculator",
    "refinance-calculator": "Refinance Calculator: Savings and Break-Even",
    "equity-calculator": "Home Equity Calculator: Usable Equity",
    "investment-property-calculator": "Investment Property Calculator: Yield and Cash Flow",
    "construction-interest-calculator": "Construction Loan Interest Calculator",
    "asset-finance-calculator": "Asset and Equipment Finance Calculator",
    "commercial-serviceability-calculator": "Commercial Loan Serviceability Calculator: ICR and DSCR",
}

# Under each calculator: how to read the result, and the pages that go with it.
EXPLAIN = {
    "borrowing-power-calculator": ([
        ("What moves the result", ["Income and existing debts do most of the work. Credit cards count at their full limit, even with nothing owing, so closing a card you do not use can lift the figure.",
                                   "Repayments are tested at your assumed rate plus 3 percentage points. That is why the result is lower than a repayment calculator alone would suggest."]),
        ("Why a lender may differ", ["Each lender treats overtime, bonuses, rent and self-employed income in its own way, and applies its own minimum living costs. Two lenders can reach different figures for the same household."])],
        ["debt-to-income-limits", "home-loans", "self-employed-home-loans"]),
    "stamp-duty-calculator": ([
        ("What you are working out", ["Transfer duty, commonly called stamp duty, is a state or territory tax on the purchase. It is normally paid from your own funds, so it sits on top of the deposit.",
                                      "Funds to complete adds the deposit, the duty and your own estimate of legal and inspection costs."]),
        ("If you are a first home buyer", ["The result does not include first home buyer concessions, which can reduce duty or remove it. The rules, price limits and dates are set by each state."])],
        ["first-home-buyers", "lenders-mortgage-insurance", "home-loans"]),
    "repayment-calculator": ([
        ("Principal and interest, or interest only", ["With principal and interest, each repayment reduces the debt. With interest only, repayments are lower at first, but the balance does not fall and repayments rise when the period ends."]),
        ("Term and frequency", ["A longer term lowers each repayment and raises the total interest. Try the same loan over 25 and 30 years to see the difference.",
                                "The weekly and fortnightly figures here are worked out for that frequency. Some lenders halve or quarter the monthly repayment instead, which pays the loan off sooner."])],
        ["home-loans", "refinancing", "borrowing-power-calculator"]),
    "extra-repayments-calculator": ([
        ("Extra repayments or an offset", ["Both reduce the balance on which interest is charged. Money in an offset account stays in your account. Money paid into the loan may be available through redraw, on the lender's terms."]),
        ("Check the loan first", ["Fixed-rate loans often limit extra repayments, and not every loan has a full offset. An offset may also come with a higher rate or an annual fee, so compare the saving with the cost."])],
        ["refinancing", "cost-of-refinancing", "home-loans"]),
    "refinance-calculator": ([
        ("Read the break-even first", ["The break-even is how long the lower repayment takes to recover the cost of moving. If you may sell or refinance again before then, switching is unlikely to be worthwhile."]),
        ("Compare on the same term", ["This calculator keeps the remaining term the same for both loans. Restarting at 30 years would show a lower repayment and could still cost more in total."])],
        ["cost-of-refinancing", "refinancing", "cross-collateralisation"]),
    "equity-calculator": ([
        ("Equity and usable equity", ["Equity is the property's value less what you owe. Usable equity is the part a lender may let you borrow against, which depends on the lending ratio."]),
        ("What a lender will also check", ["The lender relies on its own valuation, and you must be able to afford the larger loan. Above 80% of the value, lenders mortgage insurance usually applies."])],
        ["cross-collateralisation", "investment-lending", "lenders-mortgage-insurance"]),
    "investment-property-calculator": ([
        ("Gross and net yield", ["Gross yield is a year of rent divided by the price. Net yield takes off vacancy and running costs, so it is the more useful figure when comparing properties."]),
        ("What cash flow shows", ["A negative result means the property would need money from your other income each year. A lender will want to see that you can meet that and still pass its assessment."])],
        ["investment-lending", "debt-to-income-limits", "equity-calculator"]),
    "construction-interest-calculator": ([
        ("Why the interest grows", ["Interest is charged only on what has been drawn. It starts with the land and rises as each stage of the build is paid, so the final months cost the most."]),
        ("Allow for overlap and delay", ["Many people pay rent or another loan during a build. Try a longer build time to see what a delay would add."])],
        ["construction-loan-progress-payments", "construction-finance", "development-finance"]),
    "asset-finance-calculator": ([
        ("What a balloon does", ["A balloon leaves part of the debt to the end, which lowers each repayment and increases the total interest. When it falls due, you pay it, refinance it or sell the asset."]),
        ("Match the term to the asset", ["A term longer than the asset's working life can leave you repaying something you have already replaced. Your accountant can advise on GST and depreciation."])],
        ["asset-finance", "tradie-vehicle-equipment-finance", "commercial-lending"]),
    "commercial-serviceability-calculator": ([
        ("ICR and DSCR", ["The interest cover ratio (ICR) compares income with interest only. The debt service cover ratio (DSCR) compares income with principal and interest. A result of 1.5 means income is one and a half times the repayments."]),
        ("If cover is short", ["A smaller loan, a longer term, more income or additional security can each change the answer. Lenders also look at the lease, the tenant and the property."])],
        ["commercial-lending", "private-lending", "smsf-lending"]),
}
