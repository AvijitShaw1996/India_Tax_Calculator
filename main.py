from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse 
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from ITR_Calculator import calculate_salary


# 1. Initialize the FastAPI application
app = FastAPI(
    title="India Income Tax & Net Salary Calculator API",
    description="Calculates Old and New Regime income tax and monthly net in-hand salary.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="static", check_dir=False), name="static")

# 2. Enable CORS so your frontend developer's webpage can connect to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace "*" with your live website domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 3. Define the expected JSON input structure with default sample values
class SalaryRequest(BaseModel):
    CTC: float | str = Field(..., example=1550000)
    Regime: str = Field(default="New", example="Old")
    Deductions: dict[str, float | int | str | None] = Field(
        default_factory=lambda: {"Gratuity": 37272, "Employer_PF": 36000, "NPS": 0}
    )
    Payroll_Deduction: dict[str, float | int | str | None] = Field(
        default_factory=lambda: {
            "Employee_PF": 36000,
            "Employer_PF": 36000,
            "Health_Insurance": 18444,
            "Professional Tax": 2400,
        }
    )
    Old_Deduction: dict[str, float | int | str | None] = Field(
        default_factory=lambda: {"Gratuity": 37272, "Employer_PF": 36000}
    )
    Old_Relaxation: dict[str, float | int | str | None] = Field(
        default_factory=lambda: {
            "City": "Hyderabad",
            "HRA_Received": 387504,
            "House_Rent": 192000,
            "Professional Tax": 2400,
            "Employee_PF": 36000,
            "LIC": 36543,
            "Tuition_Fees": 15600,
            "Home_Loan_Principal": 0,
            "Personal_NPS": 0,
            "Corporate_NPS": 0,
            "Personal_Mediclaim": 10941,
            "Parents_Mediclaim": 18444,
            "Base_Salary": 775008,
        }
    )
    Age_Group: dict[str, int | float | None] = Field(
        default_factory=lambda: {
            "Emp_Age": 30,
            "Emp_Spause_Age": 28,
            "Emp_Father_Age": 58,
            "Emp_Mother_Age": 54,
        }
    )


# 4. Health check route
@app.get("/")
def home():
    return FileResponse("index.html")


# Serve the index.html test page
@app.get("/app")
def serve_frontend():
    return FileResponse("index.html")

# 5. Single-regime calculation endpoint
@app.post("/calculate")
def calculate_tax_endpoint(data: SalaryRequest):
    try:
        return calculate_salary(
            CTC=data.CTC,
            Regime=data.Regime,
            Deductions=data.Deductions,
            Payroll_Deduction=data.Payroll_Deduction,
            Old_Deduction=data.Old_Deduction,
            Old_Relaxation=data.Old_Relaxation,
            Age_Group=data.Age_Group,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Calculation error: {str(exc)}")


# 6. Side-by-side Old vs. New Regime comparison endpoint
@app.post("/compare")
def compare_regimes_endpoint(data: SalaryRequest):
    try:
        new_result = calculate_salary(
            CTC=data.CTC,
            Regime="New",
            Deductions=data.Deductions,
            Payroll_Deduction=data.Payroll_Deduction,
        )
        old_result = calculate_salary(
            CTC=data.CTC,
            Regime="Old",
            Old_Deduction=data.Old_Deduction,
            Old_Relaxation=data.Old_Relaxation,
            Age_Group=data.Age_Group,
        )

        tax_diff = round(old_result["Total_TDS"] - new_result["Total_TDS"], 2)
        better_regime = "New" if tax_diff > 0 else ("Old" if tax_diff < 0 else "Equal")

        return {
            "New_Regime": new_result,
            "Old_Regime": old_result,
            "Recommendation": {
                "Better_Regime": better_regime,
                "Yearly_Tax_Saved": abs(tax_diff),
                "Monthly_Take_Home_Gain": round(abs(tax_diff) / 12, 2),
            },
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Comparison error: {str(exc)}")
