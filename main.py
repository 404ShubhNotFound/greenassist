from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

# --- 1. CONFIGURATION ---
# This matches the "x-api-key" you set in the Configuration Fields.
# In a real app, use environment variables. For the hackathon, this is fine.
API_KEY_SECRET = "my_super_secret_hackathon_key" 

# --- 2. DATA MODELS (Matches your Schema) ---
class ImpactRequest(BaseModel):
    material: str  # e.g., "plastic_bottle", "aluminum_can"
    quantity: int  # e.g., 5, 10

class ImpactResponse(BaseModel):
    co2_saved_kg: float
    energy_saved_kwh: float
    message: str

# --- 3. IMPACT LOGIC (The "Brain") ---
# Multipliers per unit (approximate values for hackathon demo)
IMPACT_FACTORS = {
    "plastic_bottle": {"co2": 0.08, "energy": 0.1},   # per bottle
    "aluminum_can":   {"co2": 0.17, "energy": 0.4},   # per can
    "glass_bottle":   {"co2": 0.35, "energy": 0.05},  # per bottle
    "paper_kg":       {"co2": 0.90, "energy": 4.0},   # per kg
    "cardboard_box":  {"co2": 0.50, "energy": 2.5},   # per box
}

# --- 4. THE ENDPOINT ---
@app.post("/calculate", response_model=ImpactResponse)
async def calculate_impact(
    request: ImpactRequest, 
    x_api_key: Optional[str] = Header(None) # Reads the header from Tool Config
):
    # A. Security Check
    if x_api_key != API_KEY_SECRET:
        raise HTTPException(status_code=401, detail="Invalid API Key")

    # B. Validate Material
    material_data = IMPACT_FACTORS.get(request.material.lower())
    if not material_data:
        raise HTTPException(status_code=400, detail=f"Material '{request.material}' not supported.")

    # C. Perform Calculation
    total_co2 = round(material_data["co2"] * request.quantity, 2)
    total_energy = round(material_data["energy"] * request.quantity, 2)

    # D. Generate Motivational Message
    msg = f"Awesome! Recycling {request.quantity} {request.material.replace('_', ' ')}s saves {total_energy} kWh of energy."

    return {
        "co2_saved_kg": total_co2,
        "energy_saved_kwh": total_energy,
        "message": msg
    }

# --- 5. ROOT ENDPOINT (Just to check if it's running) ---
@app.get("/")
def read_root():
    return {"status": "GreenGuide Impact API is running!"}