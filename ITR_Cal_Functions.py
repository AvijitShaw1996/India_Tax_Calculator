def calculate_progressive_tax(TDS_Salary: float) -> dict:
    if TDS_Salary <= 0:
        return 0.0

    # Section 87A Rebate: Zero tax if TDS_Salary <= ₹12,00,000 (FY 2025-26 / TY 2026-27)
    if TDS_Salary <= 1_200_000:
        return 0.0

    # 1. Progressive Slab Calculation (New Regime)
    new_regime_slabs = [
        (400_000, 0.00),
        (800_000, 0.05),
        (1_200_000, 0.10),
        (1_600_000, 0.15),
        (2_000_000, 0.20),
        (2_400_000, 0.25),
        (float("inf"), 0.30),
    ]

    Yearly_TDS = 0.0
    prev_limit = 0.0

    for upper_limit, rate in new_regime_slabs:
        if TDS_Salary <= prev_limit:
            break
        taxable_in_slab = min(TDS_Salary, upper_limit) - prev_limit
        Yearly_TDS += round(taxable_in_slab * rate, 2)
        prev_limit = upper_limit

    # 2. Surcharge Calculation (New Regime rates: 10%, 15%, capped at 25%)
    surcharge_rate = 0.0
    if TDS_Salary > 20_000_000:      # Above ₹2 Crore (capped at 25% even above ₹5 Crore)
        surcharge_rate = 0.25
    elif TDS_Salary > 10_000_000:    # ₹1 Crore – ₹2 Crore
        surcharge_rate = 0.15
    elif TDS_Salary > 5_000_000:     # ₹50 Lakh – ₹1 Crore
        surcharge_rate = 0.10

    surcharge = round(Yearly_TDS * surcharge_rate,2)

    # 3. Health & Education Cess (4% on Base Tax + Surcharge)
    tax_plus_surcharge = Yearly_TDS + surcharge
    cess = round(tax_plus_surcharge * 0.04, 2)
    Total_Yearly_TDS = round(tax_plus_surcharge + cess, 2)

    return (Total_Yearly_TDS)

def calculate_old_progressive_tax(TDS_Salary: float, age: int) -> float:
    if TDS_Salary <= 0:
        return 0.0

    # Section 87A Rebate: Zero tax for resident individuals with taxable income <= 5,00,000
    if TDS_Salary <= 500_000:
        return 0.0

    # Select basic exemption limit based on age
    if age >= 80:
        nil_limit = 500_000
    elif age >= 60:
        nil_limit = 300_000
    else:
        nil_limit = 250_000

    # (upper_limit, tax_rate) for Old Regime
    old_regime_slabs = [
        (nil_limit, 0.00),
        (500_000, 0.05),
        (1_000_000, 0.20),
        (float("inf"), 0.30),
    ]

    Yearly_TDS = 0.0
    prev_limit = 0.0

    for upper_limit, rate in old_regime_slabs:
        if TDS_Salary <= prev_limit:
            break
        # Handles cases where nil_limit == 500,000 (super senior citizens)
        if upper_limit > prev_limit:
            taxable_in_slab = min(TDS_Salary, upper_limit) - prev_limit
            Yearly_TDS += taxable_in_slab * rate
            prev_limit = upper_limit

     # 3. Surcharge Calculation (Old Regime rates: 10%, 15%, 25%, 37%)
    surcharge_rate = 0.0
    if TDS_Salary > 50_000_000:      # Above ₹5 Crore
        surcharge_rate = 0.37
    elif TDS_Salary > 20_000_000:    # ₹2 Crore – ₹5 Crore
        surcharge_rate = 0.25
    elif TDS_Salary > 10_000_000:    # ₹1 Crore – ₹2 Crore
        surcharge_rate = 0.15
    elif TDS_Salary > 5_000_000:     # ₹50 Lakh – ₹1 Crore
        surcharge_rate = 0.10

    surcharge = round(Yearly_TDS * surcharge_rate, 2)

    # 4. Health & Education Cess (4% on Base Tax + Surcharge)
    tax_plus_surcharge = Yearly_TDS + surcharge
    cess = round(tax_plus_surcharge * 0.04, 2)
    Total_Yearly_TDS = round(tax_plus_surcharge + cess, 2)

    return (Total_Yearly_TDS)

def HRA_Calculation(HRA_Received, Base_Salary, City, House_Rent):
    # It will choose the lowest one from all 3 annual figures calculation
    if House_Rent <= 0 or HRA_Received <= 0:
        return 0.0
    # First One
    First_Figure = HRA_Received  #The Actual HRA Received yearly

    # Second One
    Second_Figure = max(0.0, House_Rent - (0.10 * Base_Salary))

    #3rd Figure
    Cities = ("delhi", "mumbai", "kolkata", "chennai", "bengaluru", "hyderabad", "pune", "ahmedabad")
    if City and City.strip().lower() in Cities:
        Third_figure = (Base_Salary*0.5)
    else:
        Third_figure = (Base_Salary*0.4)
    return min(Third_figure, Second_Figure, First_Figure)

def Calculate_80C (items):
    return min(150000,sum(items))       #Item comes as Tuple Data Type

def Calculate_80D(Personal_Mediclaim,Parents_Mediclaim,clean_Age_Group):
    Emp_Age = (clean_Age_Group.get("Emp_Age"))
    Emp_Spause_Age = (clean_Age_Group.get("Emp_Spause_Age"))
    Emp_Father_Age = (clean_Age_Group.get("Emp_Father_Age"))
    Emp_Mother_Age = (clean_Age_Group.get("Emp_Mother_Age"))

    Self_Limit = 50000.0 if max(Emp_Age, Emp_Spause_Age) >= 60 else 25000.0
    Parents_Limit = 50000.0 if max(Emp_Father_Age, Emp_Mother_Age) >= 60 else 25000.0
    return min(Personal_Mediclaim,Self_Limit) + min(Parents_Mediclaim,Parents_Limit)

