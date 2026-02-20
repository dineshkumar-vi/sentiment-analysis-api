from pydantic import BaseModel, Field

class PricingRecommendation(BaseModel):
    ltv: int = Field(description= "Ltv Score")
    credit_score: int = Field(description= "Credit Score")
    dti_ratio: float = Field(description= "DTI Ratio")
    loan_type: str = Field(description= "Loan Type")
    loan_term: int = Field(description= "Loan Term")
    description: str = Field(description= "Description")