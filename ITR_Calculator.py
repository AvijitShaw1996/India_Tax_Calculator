from operator import itemgetter
# Accepts CTC, tax regime, and optional deduction dictionaries (allowing strings or None from web forms)
def calculate_salary(
        CTC: float | str, 
        Regime: str, 
        Deductions: dict [str,float | int | str | None] | None = None,
        Payroll_Deduction: dict [str,float | int | str | None] | None = None,
        Old_Deduction: dict [str,float | int | str | None] | None = None,
        Old_Relaxation: dict [str,float | int | str | None] | None = None,
        Age_Group: dict [str, int | None] | None = None,
        ): 

    # Safely initialize omitted deduction inputs as empty dictionaries to avoid NoneType errors
    Deductions = Deductions or {}
    Payroll_Deduction = Payroll_Deduction or {}
    Old_Deduction = Old_Deduction or {}
    Old_Relaxation = Old_Relaxation or {}
    Age_Group = Age_Group or {}
    
    # Safely convert blank strings or None values to 0.0 and valid numeric inputs to float
    def to_float(value) -> float:
        if value in (None, ""):
            return 0.0
        return float(value)

    CTC = to_float(CTC)

    # Extract and sanitize CTC-level employer deductions into reliable float values
    clean_deductions = {
        "Gratuity": to_float(Deductions.get("Gratuity")),   #• .get will "Look for 'Gratuity'. If it's there, give me its value; if it's missing, just return None instead of crashing."
        "Employer_PF": to_float(Deductions.get("Employer_PF")),
        "NPS": to_float(Deductions.get("NPS")),
        # "Surcharge": to_float(Deductions.get("Surcharge")),
    }

    clean_Payroll_Deduction = {
        "Employee_PF": to_float(Payroll_Deduction.get("Employee_PF")),
        "Health_Insurance": to_float(Payroll_Deduction.get("Health_Insurance")),
        "Professional Tax": to_float(Payroll_Deduction.get("Professional Tax")),
    }

    clean_Old_Deduction = {
        "Gratuity": to_float(Old_Deduction.get("Gratuity")),
        "Employer_PF": to_float(Old_Deduction.get("Employer_PF")),
    }

    clean_Old_Relaxation = {
        "Employee_PF": to_float(Old_Relaxation.get("Employee_PF")),
        "Corporate_NPS": to_float(Old_Relaxation.get("Corporate_NPS")),
        "Personal_NPS": to_float(Old_Relaxation.get("Personal_NPS")),
        "Professional Tax" : to_float(Old_Relaxation.get("Professional Tax")),
        "LIC": to_float(Old_Relaxation.get("LIC")),
        "Tuition_Fees": to_float(Old_Relaxation.get("Tuition_Fees")),
        "Home_Loan_Principal": to_float(Old_Relaxation.get("Home_Loan_Principal")),
        "HRA_Received":  to_float(Old_Relaxation.get("HRA_Received")),
        "House_Rent": to_float(Old_Relaxation.get("House_Rent")),
        "Personal_Mediclaim": to_float(Old_Relaxation.get("Personal_Mediclaim")),
        "Parents_Mediclaim": to_float(Old_Relaxation.get("Parents_Mediclaim")),
        "Base_Salary": to_float(Old_Relaxation.get("Base_Salary")),
        "Emp_Age": to_float(Old_Relaxation.get("Emp_Age")),
        "Emp_Spause_Age": to_float(Old_Relaxation.get("Emp_Spause_Age")),
        "Emp_Father_Age": to_float(Old_Relaxation.get("Emp_Father_Age")),
        "Emp_Mother_Age": to_float(Old_Relaxation.get("Emp_Mother_Age")),
        "City": (Old_Relaxation.get("City")),
    }

    clean_Age_Group = {
        "Emp_Age": to_float(Age_Group.get("Emp_Age")),
        "Emp_Spause_Age": to_float(Age_Group.get("Emp_Spause_Age")),
        "Emp_Father_Age": to_float(Age_Group.get("Emp_Father_Age")),
        "Emp_Mother_Age": to_float(Age_Group.get("Emp_Mother_Age")),
    }

    if Regime and Regime.strip().lower() == "new":
        Total_CTC_Deduction = sum(clean_deductions.values())
        Gross_Salary = round(CTC - Total_CTC_Deduction, 2)
        Total_Payroll_Deduction = (sum(clean_Payroll_Deduction.values()))
        from ITR_Cal_Functions import calculate_progressive_tax
        Standard_Relaxation = 75000
        TDS_Salary = max(0.0, (Gross_Salary - Standard_Relaxation))
        if TDS_Salary > 1200000:
            Yearly_TDS = calculate_progressive_tax(TDS_Salary)
        else:
            Yearly_TDS = 0.0

        Monthly_TDS = round(Yearly_TDS/12, 2)
        After_Tax_Salary = Gross_Salary - Yearly_TDS
        Net_Income = After_Tax_Salary - Total_Payroll_Deduction

        return{
            "CTC": CTC, 
            "Regime": Regime, 
            "Gross_Salary": Gross_Salary, 
            "TDS_Salary": TDS_Salary, 
            "Total_TDS": Yearly_TDS, 
            "Monthly_TDS": Monthly_TDS, 
            "After_Tax_Salary": After_Tax_Salary,
            "Payroll_Deduction": sum(clean_Payroll_Deduction.values()),
            "Yearly_Net_Income": Net_Income,
            "Monthly_Net_Income": round(Net_Income/12, 2)
            }
    else:
        Total_CTC_Deduction = sum(clean_Old_Deduction.values())
        Gross_Salary = CTC - Total_CTC_Deduction
        Total_Payroll_Deduction = sum(itemgetter("Employee_PF", "Professional Tax", "Corporate_NPS")(clean_Old_Relaxation)) # Itemgetter will look for these Keys only in given dictionary and give the sum to Total_Payroll_Deduction
        from ITR_Cal_Functions import calculate_old_progressive_tax
        from ITR_Cal_Functions import HRA_Calculation 
        from ITR_Cal_Functions import Calculate_80C 
        from ITR_Cal_Functions import Calculate_80D
        HRA_Exemption = HRA_Calculation(*itemgetter("HRA_Received", "Base_Salary", "City", "House_Rent")(clean_Old_Relaxation))   # w/o STAR (*) itemgetter return a single tuple. 
        Total_80C = Calculate_80C(itemgetter("Employee_PF", "LIC", "Tuition_Fees", "Home_Loan_Principal")(clean_Old_Relaxation))
        Total_80D = Calculate_80D(clean_Old_Relaxation["Personal_Mediclaim"],clean_Old_Relaxation["Parents_Mediclaim"],(clean_Age_Group))
        #Calculating the final Personal NPS
        Personal_NPS = min(50000, clean_Old_Relaxation["Personal_NPS"])
        #Calculating the final Corporate NPS
        Corporate_NPS = min(clean_Old_Relaxation["Base_Salary"]*0.1, clean_Old_Relaxation["Corporate_NPS"])

        Standard_Relaxation = 50000

        TDS_Salary = max(0,0, (Gross_Salary - (HRA_Exemption + Total_80C + Total_80D + Personal_NPS + Corporate_NPS + Standard_Relaxation + clean_Old_Relaxation["Professional Tax"])))
        if TDS_Salary > 500000:
            Yearly_TDS = calculate_old_progressive_tax(TDS_Salary,clean_Age_Group["Emp_Age"])
        else:
            Yearly_TDS = 0.0
            Monthly_TDS = 0.0
            TDS_Salary = 0.0

        Monthly_TDS = round(Yearly_TDS/12, 2)
        After_Tax_Salary = Gross_Salary - Yearly_TDS
        Net_Income = After_Tax_Salary - Total_Payroll_Deduction

        return{
            "CTC": CTC, 
            "Regime": Regime, 
            "Gross_Salary": Gross_Salary, 
            "TDS_Salary": TDS_Salary, 
            "Total_TDS": Yearly_TDS, 
            "Monthly_TDS": Monthly_TDS, 
            "After_Tax_Salary": After_Tax_Salary,
            "Payroll_Deduction": Total_Payroll_Deduction,
            "Yearly_Net_Income": Net_Income,
            "Monthly_Net_Income": round(Net_Income/12, 2)
            }

