SHAP_EXPLANATIONS = {
    "Number of Plugs": {
        "reduced": {
            "down": "Smart plug(s) was reduced, indicating fewer idle or always-on appliances. This directly lowered unnecessary electricity usage and helped save energy.",
            "up": "Even though smart plug(s) reduced, other systems increased consumption, offsetting the benefits and raising overall energy use.",
        },
        "unchanged": {
            "down": "Plug usage stayed the same, but the rest of the building became more efficient, reducing the relative contribution from plug loads.",
            "up": "Plug usage did not change, but other systems became more efficient, making this constant load more significant and increasing total predicted energy.",
        },
        "increased": {
            "down": "Despite increased plug usage, better management or scheduling reduced its negative impact, leading to a net decrease in predicted energy.",
            "up": "Higher plug usage added base load, raising total energy consumption.",
        },
    },
    "HVAC Load Points": {
        "reduced": {
            "down": "HVAC usage was lowered through better setpoints, schedules, or occupancy detection, directly reducing energy usage.",
            "up": "HVAC use dropped, but temperature imbalance may have caused other systems to compensate, raising energy use.",
        },
        "unchanged": {
            "down": "HVAC remained steady while other improvements reduced total energy demand.",
            "up": "HVAC stayed the same, but external factors like weather may have increased its workload, raising energy consumption.",
        },
        "increased": {
            "down": "HVAC usage went up slightly to preserve comfort, but this may have avoided larger inefficiencies elsewhere.",
            "up": "More HVAC activity led to increased cooling or heating demands, driving up energy use.",
        },
    },
    "Indoor Temperature (°C)": {
        "increased": {
            "down": "Indoor temperature increased toward outdoor ambient, reducing the gap and lowering cooling or heating needs.",
            "up": "Temperature increased too much, causing dehumidifiers or fans to work harder, raising energy use.",
        },
        "decreased": {
            "down": "Lower indoor temperature stayed within comfort limits, with minimal extra HVAC demand.",
            "up": "Temperature dropped too far from ambient, requiring HVAC to work harder and raising energy use.",
        },
        "unchanged": {
            "down": "Indoor temperature remained stable while other optimizations reduced energy consumption.",
            "up": "Constant temperature became harder to maintain as other systems changed, increasing energy use.",
        },
    },
    "Water Usage (liters/day)": {
        "reduced": {
            "down": "Lower water usage reduced pumping and heating needs, contributing to energy savings.",
            "up": "Water usage decreased, but humidity control systems may have compensated, increasing energy use.",
        },
        "unchanged": {
            "down": "Water systems stayed constant while other optimizations improved efficiency.",
            "up": "Static water use stood out more as other systems improved, raising energy prediction.",
        },
        "increased": {
            "down": "Water usage increased, but may have aligned with efficient operations or non-peak periods, minimizing energy impact.",
            "up": "More water usage increased load on pumps and heating, raising energy consumption.",
        },
    },
    "Lighting Points": {
        "reduced": {
            "down": "Lights were dimmed or turned off in unoccupied areas, directly lowering energy usage.",
            "up": "Lighting was reduced, but occupants may have clustered in lit areas, increasing other systems' usage.",
        },
        "unchanged": {
            "down": "Lighting load stayed efficient while improvements elsewhere reduced total demand.",
            "up": "Lighting stayed constant, but became more dominant as other loads dropped, increasing its impact.",
        },
        "increased": {
            "down": "More lighting usage was scheduled efficiently or matched with solar periods, reducing energy impact.",
            "up": "Increased lighting usage raised the base electrical load and pushed up total energy consumption.",
        },
    },
}


def get_shap_explanation(feature: str, delta: str, shap_impact: str) -> str:
    try:
        return SHAP_EXPLANATIONS[feature][delta][shap_impact]
    except KeyError:
        return "No explanation available for this combination."
