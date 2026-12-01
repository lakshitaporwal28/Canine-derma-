"""
Dog Skin Disease Knowledge Base & Veterinary Advisory
Contains clinical descriptions, common symptoms, precautions, and veterinary recommendations
for all 6 target classes in the VetDerm canine dermatology dataset.
"""

DOG_DISEASE_INFO = {
    "Demodicosis": {
        "display_name": "Demodicosis (Demodex Mange)",
        "common_name": "Demodectic Mange",
        "category": "Parasitic Dermatosis",
        "description": "Demodicosis is an inflammatory parasitic skin disease caused by an overpopulation of Demodex mites (primarily Demodex canis) within the hair follicles and sebaceous glands of dogs. While microscopic mites are normal flora in canine skin, immune compromise or juvenile susceptibility can lead to proliferation and clinical lesions.",
        "symptoms": [
            "Patches of localized or generalized hair loss (alopecia), often around the eyes, muzzle, and paws",
            "Red, inflamed skin (erythema) with scaling or crusting",
            "Secondary bacterial pustules, folliculitis, or deep furunculosis",
            "Skin hyperpigmentation (darkening) and thickening in chronic areas",
            "Mild to severe pruritus (itching), particularly when secondary infection is present"
        ],
        "precautions": [
            "Do not administer over-the-counter flea/tick or mite washes without veterinary guidance, as some can be toxic or ineffective.",
            "Maintain meticulous hygiene; clean the dog's bedding, brushes, and sleeping areas in hot water regularly.",
            "Avoid corticosteroid or immunosuppressive medications unless explicitly prescribed by a veterinarian, as they can exacerbate mite multiplication.",
            "Ensure a high-quality, balanced diet rich in omega-3 and omega-6 fatty acids to bolster skin barrier function.",
            "Monitor littermates or other dogs if juvenile-onset is suspected, although Demodex is generally not contagious to healthy dogs."
        ],
        "vet_recommendation": "Prompt veterinary consultation is strongly recommended. A definitive diagnosis requires deep skin scrapings or trichograms examined under microscopy. Your veterinarian can prescribe modern, targeted isoxazoline acaricides and treat secondary bacterial infections.",
        "severity": "Moderate to High",
        "urgency": "Schedule a veterinary exam within 24–48 hours, especially if lesions are spreading or skin appears infected."
    },

    "Dermatitis": {
        "display_name": "Canine Dermatitis",
        "common_name": "Dermatitis / Skin Inflammation",
        "category": "Inflammatory Dermatosis",
        "description": "Canine dermatitis encompasses inflammation of the dermis and epidermis, often triggered by environmental contact allergens, atopy, flea bite sensitivity, moist hot spots (acute moist dermatitis), or superficial pyoderma. It presents with visible redness, irritation, and discomfort.",
        "symptoms": [
            "Erythema (intense redness) and warmth over the affected skin surface",
            "Frequent scratching, licking, rubbing, or chewing of paws, belly, ears, or groin",
            "Moist, weeping lesions, papules, epidermal collarettes, or localized crusts",
            "Unpleasant skin odor due to secondary bacterial or yeast overgrowth",
            "Hair thinning or broken hairs from self-trauma"
        ],
        "precautions": [
            "Use an Elizabethan collar (E-collar/cone) to prevent self-trauma, licking, and secondary bacterial contamination.",
            "Gently clean the affected area with saline solution or a veterinarian-approved chlorhexidine antiseptic wipe; avoid rubbing.",
            "Do not apply human anti-itch ointments, tea tree oil, or hydrocortisone creams, which can be toxic if ingested by your dog.",
            "Review recent environmental changes: new shampoos, detergents, carpets, foods, or walks in tall grass and weeds.",
            "Keep the affected skin cool and dry; avoid warm, humid environments that encourage bacterial growth."
        ],
        "vet_recommendation": "Veterinary evaluation is advised to identify the underlying trigger (allergic, infectious, or contact) and prevent chronic skin thickening. The vet may perform skin cytology and recommend tailored antihistamines, topical antiseptics, or targeted anti-inflammatory therapy.",
        "severity": "Moderate",
        "urgency": "Consult a veterinarian within 2–3 days, or sooner if the dog is showing signs of severe distress or rapid lesion oozing."
    },

    "Fungal_infections": {
        "display_name": "Fungal Infection / Malassezia",
        "common_name": "Fungal / Yeast Infection",
        "category": "Mycotic Dermatosis",
        "description": "Canine fungal and yeast infections (most notably Malassezia pachydermatis dermatitis) occur when opportunistic fungal organisms proliferate in skin folds, paws, ears, or moisture-prone areas, often secondary to allergies, endocrine disorders, or antibiotic therapy.",
        "symptoms": [
            "Greasy, oily skin accompanied by a characteristic sweet or 'musty' odor",
            "Lichenification (thickened, elephant-like skin) and hyperpigmentation (dark gray/black skin)",
            "Intense, persistent itching, head shaking, or constant paw licking",
            "Redness, flaky yellowish scale, and waxy discharge in skin folds or claw beds",
            "Rusty reddish staining on paws or belly fur from chronic saliva contact"
        ],
        "precautions": [
            "Keep moisture-prone regions (skin folds, underbelly, interdigital spaces) clean and thoroughly dried after baths or rain.",
            "Use only veterinarian-formulated medicated antifungal/antiseborrheic shampoos (e.g., containing chlorhexidine and ketoconazole or miconazole).",
            "Allow prescribed medicated shampoo lather to sit on skin for the recommended 10 minutes before rinsing thoroughly.",
            "Do not attempt home vinegar soaks on open or raw sores as they cause intense stinging and skin irritation.",
            "Disinfect grooming tools, brushes, and nail clippers after every grooming session."
        ],
        "vet_recommendation": "Consult your veterinarian for tape-strip cytology or skin impression smears. Confirmatory diagnosis is essential because fungal infections frequently coexist with bacterial pyoderma and require targeted topical or oral antifungal therapy.",
        "severity": "Moderate to High",
        "urgency": "Schedule a vet consultation within 2–4 days to prevent chronic lichenification and deeper tissue involvement."
    },

    "Healthy": {
        "display_name": "Healthy Skin",
        "common_name": "Healthy Skin / No Obvious Pathogen Detected",
        "category": "Normal / Unremarkable",
        "description": "The analyzed image does not exhibit distinctive visual characteristics of the trained canine dermatological disease classes (such as Ringworm, Demodicosis, Dermatitis, or active Fungal Infection). The skin appears intact without overt lesions, severe erythema, or diffuse alopecia.",
        "symptoms": [
            "No prominent redness, erythema, or swelling visible",
            "Smooth, continuous hair coat without focal moth-eaten bald patches",
            "Absence of crusts, pustules, open sores, or oozing lesions",
            "Normal skin pigmentation and texture without greasy exudate",
            "Dog is behaving comfortably without excessive, localized licking or scratching"
        ],
        "precautions": [
            "Please note: An AI visual screening result of 'Healthy' does NOT guarantee that the dog is free from all medical, parasitic, or microscopic skin conditions.",
            "Continue routine canine hygiene: regular brushing, gentle dog-specific baths, and tick/flea prevention.",
            "Inspect your dog's skin, ears, paws, and underbelly weekly for early changes in color, texture, or parasite presence.",
            "Maintain a nutrient-dense diet with appropriate fatty acid levels to support skin lipid barrier integrity.",
            "Always observe your dog's overall behavior; if your dog is scratching, whining, or shaking their head, clinical inspection is still warranted."
        ],
        "vet_recommendation": "Even if this screening suggests healthy skin, this application is an AI-assisted screening tool and NOT a substitute for professional veterinary diagnostics. If your dog exhibits itchiness, behavioral changes, or subtle discomfort, schedule a routine checkup with a licensed veterinarian.",
        "severity": "None",
        "urgency": "No immediate urgent care required based on this scan. Continue standard routine wellness checks."
    },

    "Hypersensitivity": {
        "display_name": "Canine Hypersensitivity / Allergy",
        "common_name": "Allergic Hypersensitivity Reaction",
        "category": "Immunological Dermatosis",
        "description": "Hypersensitivity dermatosis represents an acute or subacute allergic reaction of the immune system. Common causes include insect bites (fleas, bees), food protein allergies, medication reactions, or acute environmental contact allergens, manifesting as hives, wheals, or acute urticaria.",
        "symptoms": [
            "Sudden emergence of urticaria (raised bumps, welts, or hives) across the skin surface",
            "Facial swelling, particularly around the muzzle, eyelids, jowls, or ear flaps",
            "Acute, frenzied scratching, facial rubbing against carpet or furniture",
            "Localized heat, erythema, and mild to moderate restlessness or pacing",
            "Watery eyes or clear nasal discharge accompanying the reaction"
        ],
        "precautions": [
            "CRITICAL: Immediately check for respiratory distress, breathing difficulty, wheezing, or pale/blue gums. If present, treat as a medical emergency (anaphylaxis).",
            "Gently wipe down the dog's coat with a cool, damp cloth to remove residual topical contact allergens, pollen, or insect venom.",
            "Prevent your dog from scratching or pawing at facial swelling to avoid corneal abrasions or skin lacerations.",
            "Do NOT administer human antihistamines (like Benadryl) without verifying dog-safe formulations (no xylitol/decongestants) and exact dosage from a veterinarian.",
            "Document recent exposures: new treats, foods, outdoor walks, vaccines, flea treatments, or household sprays."
        ],
        "vet_recommendation": "Contact your veterinary clinic or emergency veterinary hospital immediately if facial swelling or respiratory symptoms occur. For milder persistent allergic flare-ups, a veterinarian can conduct allergy testing, prescribe safe canine antihistamines, or administer fast-acting anti-inflammatory relief.",
        "severity": "Moderate to Very High (Emergency if systemic/facial swelling occurs)",
        "urgency": "Immediate emergency care if breathing is labored or facial swelling is severe. Otherwise, see a vet within 12–24 hours."
    },

    "Ringworm": {
        "display_name": "Ringworm (Dermatophytosis)",
        "common_name": "Ringworm / Dermatophytosis",
        "category": "Zoonotic Fungal Infection",
        "description": "Ringworm is a superficial fungal infection of the keratinized skin structures, hair shafts, and claws, primarily caused by dermatophytes such as Microsporum canis. IMPORTANT: Ringworm is ZOONOTIC, meaning it is readily transmissible from dogs to humans (especially children and elderly) and other household pets.",
        "symptoms": [
            "Classic circular, expanding patches of alopecia (hair loss) with raised, red margins",
            "Brittle or broken hair shafts around the periphery of the bald lesions",
            "Flaky, cigarette-ash-like scale, crusts, or scabs in circular configurations",
            "Inflamed or darkened central clearing in the center of the ring lesion",
            "Involvement of paws, face, ear tips, tail, or generalized spreading across the body"
        ],
        "precautions": [
            "ZOONOTIC WARNING: Wash hands thoroughly with soap and water after handling your dog. Wear disposable gloves when touching the lesions.",
            "Isolate the dog from other pets and vulnerable family members until veterinary treatment is initiated.",
            "Vacuum carpets, upholstery, and floors thoroughly to eliminate infectious fungal spore-shedding hairs; dispose of vacuum bags safely.",
            "Wash the dog's bedding, toys, and grooming gear in hot water with pet-safe disinfectant or bleach dilution.",
            "Do not scratch or pick at the scabs, which can aerosolize fungal spores and spread infection across the dog's body."
        ],
        "vet_recommendation": "Prompt veterinary consultation is mandatory. The veterinarian will verify the condition using a Wood's lamp examination, microscopic trichogram, or fungal culture (DTM). Effective treatment typically requires a combination of veterinary topical dips/shampoos and oral antifungal therapy.",
        "severity": "High (Contagious & Zoonotic)",
        "urgency": "Schedule a veterinary appointment within 24 hours. Exercise strict environmental containment to prevent human transmission."
    }
}

# Synonyms and alias mapping to handle dataset variations or capitalization
DISEASE_ALIAS_MAP = {
    "demodicosis": "Demodicosis",
    "Demodicosis": "Demodicosis",
    "dermatitis": "Dermatitis",
    "Dermatitis": "Dermatitis",
    "fungal_infections": "Fungal_infections",
    "Fungal_infections": "Fungal_infections",
    "fungal infection": "Fungal_infections",
    "Fungal infection": "Fungal_infections",
    "Fungal Infections": "Fungal_infections",
    "healthy": "Healthy",
    "Healthy": "Healthy",
    "hypersensitivity": "Hypersensitivity",
    "Hypersensitivity": "Hypersensitivity",
    "ringworm": "Ringworm",
    "Ringworm": "Ringworm"
}

def get_disease_info(prediction_label: str) -> dict:
    """Safely retrieves disease information for any given prediction label."""
    if not prediction_label:
        return DOG_DISEASE_INFO["Healthy"]
        
    canonical = DISEASE_ALIAS_MAP.get(prediction_label.strip(), None)
    if canonical and canonical in DOG_DISEASE_INFO:
        return DOG_DISEASE_INFO[canonical]
        
    # Case-insensitive search
    for key, info in DOG_DISEASE_INFO.items():
        if key.lower() == prediction_label.lower():
            return info
            
    # Default fallback
    return {
        "display_name": prediction_label,
        "common_name": prediction_label,
        "category": "Canine Dermatology",
        "description": "Visual screening indicates this canine skin condition. Please consult a licensed veterinarian for a definitive clinical diagnosis.",
        "symptoms": ["Visible skin irritation or lesion observed on the specimen."],
        "precautions": [
            "Keep the affected area clean and dry.",
            "Prevent your dog from licking or scratching the area.",
            "Do not administer human medications without veterinary advice."
        ],
        "vet_recommendation": "Professional veterinary diagnosis and treatment planning is strongly advised.",
        "severity": "Moderate",
        "urgency": "Consult a veterinarian for diagnostic confirmation."
    }
