"""
AI Veterinary Explainer & Advisory Engine
Provides simple, jargon-free explanations for pet owners regarding canine dermatological conditions.
Supports Google Gemini API if GEMINI_API_KEY is configured, with a comprehensive built-in
veterinary conversational AI knowledge engine fallback that works 100% offline.
"""

import os
import re
import json
from datetime import datetime

# Common medical term glossary for easy translation
MEDICAL_GLOSSARY = {
    "erythema": "intense skin redness and warmth (similar to a severe sunburn on the skin)",
    "alopecia": "hair loss or patchy bald spots where fur has fallen out or broken off",
    "pruritus": "intense, frustrating itchiness that makes your dog constantly scratch or lick",
    "lichenification": "thickened, leathery, dark skin (like elephant skin) caused by chronic rubbing",
    "pustules": "small pimple-like bumps filled with pus from bacteria",
    "furunculosis": "deep inflammation and infected boils deep within hair follicles",
    "urticaria": "raised itchy welts or hives appearing suddenly on the skin",
    "zoonotic": "an infection that can spread from animals to humans (and other pets)",
    "acaricides": "safe, targeted veterinary medicines designed to kill microscopic skin mites",
    "epidermal collarettes": "circular rings of peeling, flaky skin where an infection is healing or spreading",
    "cytology": "a quick test where the vet gently presses tape or a glass slide to the skin to look at cells under a microscope",
    "trichogram": "examining a small pluck of dog hair under a microscope to inspect hair roots and mites",
    "demodex": "tiny microscopic cigar-shaped mites that naturally live in hair follicles but multiply when immunity drops",
    "malassezia": "a natural yeast organism that overgrows in moist skin folds and creates a greasy, musty odor",
    "e-collar": "an Elizabethan collar (plastic cone or inflatable donut) to prevent dogs from licking or biting sore skin"
}

# Plain English explanations for each disease class
DISEASE_SIMPLE_EXPLANATIONS = {
    "Demodicosis": {
        "simple_title": "Demodectic Mange (Mite Overgrowth)",
        "simple_description": "Demodicosis happens when tiny microscopic mites (called Demodex) that naturally live on your dog's skin suddenly multiply out of control. This usually happens when a puppy's immune system is still developing, or an older dog's body is fighting stress or illness. It is NOT caused by dirty surroundings, and in healthy dogs it usually doesn't spread to humans or other adult pets.",
        "simple_symptoms": [
            "Patches of missing fur (bald spots), especially around the eyes, muzzle, mouth, and front paws.",
            "Pink or reddish irritated skin with scaly, flaky dandruff-like patches.",
            "Little red bumps or pimples if secondary bacteria sneak into the hair follicles.",
            "Mild to moderate scratching, rubbing the face against carpets or furniture."
        ],
        "simple_precautions": [
            "Do NOT use harsh dips, engine oil, or grocery store flea washes; they can severely poison your dog.",
            "Never give human anti-itch creams, hydrocortisone, or steroids without a vet's approval (steroids can actually make the mites multiply faster!).",
            "Wash your dog's bedding and blankets frequently in warm water.",
            "Feed high-quality dog food to build up your dog's immune strength and natural skin barrier."
        ],
        "simple_vet_guidance": "Please take your dog to a veterinarian. The vet will do a painless 'skin scraping' to check for mites under a microscope. Today, vets have modern, safe chewable tablets (isoxazolines like Bravecto, NexGard, or Simparica) that clear up mites quickly and effectively.",
        "is_contagious": "Demodex is generally NOT contagious to healthy adult dogs, cats, or humans. It is an internal immune-related proliferation of normal skin flora.",
        "urgency_level": "Non-emergency, but schedule a vet appointment within 24 to 48 hours to prevent hair loss from spreading."
    },
    "Dermatitis": {
        "simple_title": "Canine Dermatitis (Inflamed / Irritated Skin)",
        "simple_description": "Dermatitis simply means skin inflammation or a 'flare-up'. Think of it like a rash or a fiery 'hot spot'. It can be triggered by flea bites, a new shampoo, lawn fertilizer, pollen, food sensitivities, or moisture trapped under thick fur. Your dog's skin becomes red, sensitive, and itchy.",
        "simple_symptoms": [
            "Bright red, hot skin that feels warm when you gently touch it.",
            "Moist, sticky, or oozing patches (often called 'hot spots').",
            "Frequent, obsessive licking of paws, groin, or belly.",
            "A sour or damp odor coming from the irritated patch.",
            "Broken, matted hairs or stubbly patches where your dog has been chewing."
        ],
        "simple_precautions": [
            "Put an E-collar (cone) on your dog immediately. Licking adds saliva and bacteria, turning a small rash into a severe infection within hours.",
            "Gently pat the area with a cool, clean damp washcloth or dilute veterinary chlorhexidine wipes. Keep it completely dry afterwards.",
            "Do NOT use human tea tree oil, human Neosporin, or alcohol—tea tree oil is toxic to dogs!",
            "Think about recent changes: Did you switch dog food, wash carpets with a new detergent, or walk in tall grass?"
        ],
        "simple_vet_guidance": "A vet visit is recommended within 2 to 3 days. The vet will determine if the trigger is allergies, fleas, or bacteria, and can give safe anti-itch relief (like Apoquel, Cytopoint, or medicated mousses) to soothe your pup quickly.",
        "is_contagious": "No, standard dermatitis is not contagious to humans or other pets. However, the root trigger (like fleas) can spread.",
        "urgency_level": "Moderate. If the hot spot is rapidly expanding, oozing, or causing intense pain, see a vet within 24 hours."
    },
    "Fungal_infections": {
        "simple_title": "Yeast / Fungal Skin Infection (Malassezia)",
        "simple_description": "Dogs naturally have a small amount of yeast on their skin. But when moisture, warmth, or allergies create the right environment, the yeast multiplies like crazy. It commonly strikes skin folds, floppy ears, armpits, and between the toes. It often smells distinctly like stale corn chips, wet bread, or sweet cheese.",
        "simple_symptoms": [
            "Greasy, sticky, or oily coat with yellowish waxy buildup.",
            "A distinct sweet, musty, or 'corn chip' odor that doesn't go away after regular baths.",
            "Rusty, brownish-red staining on paws and belly fur caused by enzymes in their saliva from chronic licking.",
            "Elephant-like thickened, darkened skin in stubborn areas.",
            "Head shaking, paw chewing, or scooting."
        ],
        "simple_precautions": [
            "Keep moisture-prone areas (skin folds, paws, ears) clean and thoroughly dried, especially after walks in the rain or baths.",
            "Only use veterinarian-approved antifungal shampoo (typically containing ketoconazole or miconazole and chlorhexidine).",
            "When bathing with medicated shampoo, leave the lather on the skin for a full 10 minutes before rinsing; otherwise, the yeast won't be killed.",
            "Never pour vinegar or bleach into raw, open skin folds; it causes severe stinging and chemical burns."
        ],
        "simple_vet_guidance": "Have your vet examine the skin. They will do a quick 'tape test' or swab to confirm yeast versus bacteria. Treatment usually involves medicated baths twice weekly and sometimes oral antifungal medication.",
        "is_contagious": "No, Malassezia yeast overgrowth is not contagious to humans or other dogs. It thrives only when an individual dog's skin micro-environment is imbalanced.",
        "urgency_level": "Schedule a vet appointment within 2 to 4 days before the skin becomes permanently thickened or leathery."
    },
    "Healthy": {
        "simple_title": "Healthy Skin & Fur",
        "simple_description": "Great news! The image does not show visual signs of common skin diseases like ringworm, mange, yeast, or dermatitis. Your dog's skin appears calm, intact, and well-covered by fur.",
        "simple_symptoms": [
            "Normal skin color (pale pink, black, or speckled depending on your dog's breed) without angry red spots.",
            "No bald patches, no scabs, no oozing sores, and no heavy greasy residue.",
            "Your dog is relaxed, sleeping comfortably, and not obsessively chewing or scratching."
        ],
        "simple_precautions": [
            "Keep up routine grooming: regular brushing removes dead fur and distributes natural protective oils.",
            "Stay up-to-date with vet-approved monthly flea and tick prevention.",
            "Use only gentle, pH-balanced dog shampoos (human shampoo is too acidic for canine skin).",
            "Feed a well-balanced diet with omega fatty acids (like fish oil) for a shiny, strong coat."
        ],
        "simple_vet_guidance": "No immediate clinic visit is required based on this photo. However, remember this AI is a visual screening tool. If your dog is whining, shaking their head, or scratching behind the scenes, trust your instincts and have your vet take a look during your next routine wellness exam.",
        "is_contagious": "Not applicable — the skin appears healthy.",
        "urgency_level": "No urgency. Continue routine preventative care."
    },
    "Hypersensitivity": {
        "simple_title": "Allergic Hypersensitivity / Hives",
        "simple_description": "Hypersensitivity is an acute allergic reaction—the canine equivalent of hives or an allergic flare-up. It happens when the dog's immune system overreacts to something it touched, ate, breathed, or was stung by (such as bee stings, spider bites, vaccines, or specific foods).",
        "simple_symptoms": [
            "Sudden bumpy skin, raised welts, or hives popping up under the fur.",
            "Puffy face, swelling around the muzzle, eyelids, jowls, or ears.",
            "Sudden frenzied itching, frantic rubbing of the face on rugs.",
            "Watery eyes or sneezing.",
            "CRITICAL WARNING SIGNS: Heavy panting, noisy breathing, wheezing, drooling, vomiting, or pale/bluish gums."
        ],
        "simple_precautions": [
            "FIRST CHECK BREATHING: If your dog is struggling to breathe, wheezing, or has severe facial swelling, RUSH TO AN EMERGENCY VET IMMEDIATELY (anaphylaxis).",
            "If breathing is normal, gently wipe your dog's face and paws with a cool, damp cloth to remove any remaining pollen, insect venom, or allergen.",
            "Do NOT give human allergy pills without calling a vet first—many human pills contain pseudoephedrine or artificial sweeteners (like xylitol) which are lethal to dogs.",
            "Keep your dog in a cool, quiet room to prevent body temperature from rising."
        ],
        "simple_vet_guidance": "If facial swelling is noticeable, call an emergency veterinary clinic right away. The vet can administer fast-acting antihistamines or anti-inflammatory injections that make the swelling disappear in under an hour.",
        "is_contagious": "No, allergic reactions are strictly an individual immune response and cannot spread to anyone.",
        "urgency_level": "HIGH / EMERGENCY if breathing is loud or facial swelling is spreading. Otherwise, visit a clinic within 12 to 24 hours."
    },
    "Ringworm": {
        "simple_title": "Ringworm (Contagious Fungal Infection)",
        "simple_description": "Despite the name, Ringworm is NOT caused by a worm! It is a fungal infection (called a dermatophyte) that feeds on keratin in hair, nails, and outer skin. It typically forms circular, coin-shaped bald spots with crusty borders. IMPORTANT: Ringworm is ZOONOTIC—meaning humans and other pets can catch it from your dog!",
        "simple_symptoms": [
            "Classic round, circular patches of missing hair with red or scabby edges.",
            "Brittle hair around the edges that breaks off easily when gently touched.",
            "Grayish or yellowish flakes and crusts that look like cigarette ash.",
            "Most commonly spotted on the face, tips of ears, paws, and tail.",
            "Mild itching, though some dogs surprisingly don't scratch much at all."
        ],
        "simple_precautions": [
            "WASH YOUR HANDS with warm soap and water immediately every single time you touch your dog or their bed.",
            "Keep children and elderly family members away from the dog until treatment starts, as their skin is more delicate.",
            "Isolate the dog in a comfortable, easily-cleanable room (like a bathroom or tiled room) to stop fungal spores from spreading into carpets.",
            "Wash all bedding, blankets, and grooming brushes in hot water with disinfectant or pet-safe laundry sanitizer.",
            "Vacuum rugs and furniture frequently and discard the vacuum bag or empty the canister outside."
        ],
        "simple_vet_guidance": "A prompt veterinary appointment is essential. The vet will shine a special ultraviolet light (Wood's lamp) on the spots and take a fungal culture. They will prescribe topical antifungal dips/lotions and oral antifungal medication to cure it completely.",
        "is_contagious": "YES! HIGHLY CONTAGIOUS to humans (causes round itchy red rings on skin) and other animals. Wear gloves when applying treatments.",
        "urgency_level": "Schedule a vet appointment within 24 hours to prevent household transmission."
    }
}


def _simplify_user_query(query: str) -> str:
    """Cleans and normalizes user query."""
    return query.strip().lower()


def generate_local_ai_response(user_message: str, condition: str, disease_info: dict = None) -> str:
    """
    Intelligent conversational rule-and-knowledge engine that provides friendly,
    jargon-free veterinary explanations for pet owners.
    """
    msg = _simplify_user_query(user_message)
    cond = condition.strip() if condition else "General"
    
    # Normalize condition key
    cond_key = "Healthy"
    for k in DISEASE_SIMPLE_EXPLANATIONS.keys():
        if k.lower() in cond.lower():
            cond_key = k
            break

    details = DISEASE_SIMPLE_EXPLANATIONS.get(cond_key, DISEASE_SIMPLE_EXPLANATIONS["Healthy"])
    disease_title = details["simple_title"]

    # 1. Greetings
    if any(greet in msg for greet in ["hello", "hi", "hey", "good morning", "good evening", "howdy"]):
        return (
            f"Hello there! 🐾 I am your **CanineDerm AI Assistant**.\n\n"
            f"I see your screening report is for **{disease_title}**.\n\n"
            f"Veterinary reports can sometimes use complicated medical jargon. I'm here to explain "
            f"**symptoms, precautions, what the diagnosis means, and what to ask your vet** in plain, simple English!\n\n"
            f"What would you like me to explain about your dog's scan?"
        )

    # 2. Explain Clinical Description / What is this disease in simple terms?
    if any(k in msg for k in [
        "description", "what is this", "explain this", "what does this mean", "in simple terms",
        "simple words", "explain diagnosis", "tell me about", "overview", "what does it mean"
    ]):
        desc = details["simple_description"]
        return (
            f"### 🐾 Plain-English Breakdown: {disease_title}\n\n"
            f"{desc}\n\n"
            f"**In short:**\n"
            f"• **What's happening:** It is an issue affecting your dog's outer skin and hair.\n"
            f"• **Is it an emergency?** {details['urgency_level']}\n"
            f"• **Can others catch it?** {details['is_contagious']}\n\n"
            f"💡 *Tip: Feel free to ask me about the symptoms to watch for or home precautions!*"
        )

    # 3. Explain Symptoms in Simple Terms
    if any(k in msg for k in [
        "symptom", "symptoms", "signs", "what should i look for", "what to watch", "signs to monitor"
    ]):
        syms_text = "\n".join([f"• **{s}**" for s in details["simple_symptoms"]])
        return (
            f"### 🔍 Common Symptoms to Watch For ({disease_title})\n\n"
            f"Here is what to look out for on your dog in simple terms:\n\n"
            f"{syms_text}\n\n"
            f"**What you should do:**\n"
            f"Gently part your dog's fur in good lighting once or twice daily to see if the patches are growing, changing color, or becoming moist. If your dog is scratching frantically, consider putting on a soft cone collar to protect their skin."
        )

    # 4. Explain Precautions & Home Care in Simple Terms
    if any(k in msg for k in [
        "precaution", "precautions", "care", "home care", "what should i do", "what to do", 
        "how to treat", "home remedy", "prevent", "do's and don'ts", "avoid"
    ]):
        precs_text = "\n".join([f"• {p}" for p in details["simple_precautions"]])
        return (
            f"### 🛡️ Simple Precautions & Care Tips ({disease_title})\n\n"
            f"Here are the most important things to do (and what NOT to do) right now at home:\n\n"
            f"{precs_text}\n\n"
            f"⚠️ **Golden Rule:** Never apply human over-the-counter anti-itch creams, hydrocortisone, or essential oils (like tea tree) without speaking to your vet first. Dogs instinctively lick whatever is placed on their skin, and many human ingredients are toxic to them!"
        )

    # 5. Explain Veterinary Consultation Guidance in Simple Terms
    if any(k in msg for k in [
        "vet", "veterinary", "consultation", "guidance", "doctor", "clinic", "tests", "what will the vet do"
    ]):
        return (
            f"### 🩺 What to Expect at the Vet Clinic ({disease_title})\n\n"
            f"**Why see a vet?**\n"
            f"{details['simple_vet_guidance']}\n\n"
            f"**Recommended Timeline:**\n"
            f"⏱️ {details['urgency_level']}\n\n"
            f"**Questions to ask your vet during your visit:**\n"
            f"1. *'Can we do a quick skin scraping or tape test under the microscope to be certain?'*\n"
            f"2. *'Do you recommend a medicated shampoo, topical ointment, or oral chewable medication?'*\n"
            f"3. *'How should I disinfect my dog's bedding and living area at home?'*"
        )

    # 6. Is it Contagious? (Humans / Pets)
    if any(k in msg for k in ["contagious", "spread", "catch it", "kids", "human", "family", "other dogs", "other pets"]):
        is_cont = details["is_contagious"]
        extra = ""
        if "Ringworm" in cond_key:
            extra = "\n\n⚠️ **Important Safety Steps for Ringworm:**\n• Wash your hands thoroughly with soap after petting your dog.\n• Keep your dog off couches and beds until treatment starts.\n• If you notice a small circular, itchy red ring on your own skin, consult your family doctor."
        return (
            f"### ⚠️ Is {disease_title} Contagious?\n\n"
            f"**{is_cont}**{extra}"
        )

    # 7. Bathing & Grooming Questions
    if any(k in msg for k in ["bath", "bathe", "shampoo", "wash", "grooming"]):
        if cond_key == "Fungal_infections":
            return (
                f"### 🛁 Bathing Advice for Yeast / Fungal Infections:\n\n"
                f"• Regular dog shampoo won't kill yeast. Ask your vet for a medicated shampoo containing **chlorhexidine and ketoconazole**.\n"
                f"• When washing, leave the lather on your dog's skin for **10 full minutes** before rinsing so it has time to work!\n"
                f"• Thoroughly dry your dog's paws, armpits, and skin folds with a clean towel or cool hair dryer. Yeast loves dampness!"
            )
        elif cond_key == "Ringworm":
            return (
                f"### 🛁 Bathing Advice for Ringworm:\n\n"
                f"• Avoid vigorous scrubbing or rough brushing, as this can break brittle hair shafts and spread fungal spores into the room.\n"
                f"• Your veterinarian will likely prescribe a specific antifungal dip (like lime sulfur) or medicated wash.\n"
                f"• Wear rubber gloves when bathing your dog to protect yourself."
            )
        else:
            return (
                f"### 🛁 Bathing Advice for {disease_title}:\n\n"
                f"• Use lukewarm water (hot water makes inflamed skin itch worse).\n"
                f"• Use a hypoallergenic, fragrance-free dog oatmeal shampoo.\n"
                f"• Pat the skin dry with a soft towel—never rub aggressively."
            )

    # 8. Check Medical Glossary for specific terms
    matched_terms = []
    for term, definition in MEDICAL_GLOSSARY.items():
        if term in msg:
            matched_terms.append((term, definition))
            
    if matched_terms:
        glossary_response = "### 📖 Medical Terminology Simplified:\n\n"
        for t, d in matched_terms:
            glossary_response += f"• **{t.title()}**: {d}\n\n"
        glossary_response += "If there's any other word in your report you'd like translated into plain language, just ask!"
        return glossary_response

    # 9. Low Confidence or Uncertainty
    if any(k in msg for k in ["low confidence", "uncertain", "not sure", "accuracy", "wrong"]):
        return (
            f"### ❓ Understanding Low Prediction Confidence\n\n"
            f"When the AI shows **Low Confidence (< 70%)**, it means the photo might be slightly blurry, shadowed, taken from too far away, or the dog's fur is covering the affected skin patch.\n\n"
            f"**What you should do:**\n"
            f"1. Take a new photo in bright, natural daylight.\n"
            f"2. Gently part the surrounding fur so the skin lesion is clearly in focus.\n"
            f"3. Upload it again for a fresh screening.\n"
            f"4. If in doubt, an in-person veterinary exam is always the gold standard!"
        )

    # 10. General / Fallback Response with Smart Context
    return (
        f"### 🐾 CanineDerm AI Assistant\n\n"
        f"Regarding **{disease_title}**:\n\n"
        f"**Summary:** {details['simple_description']}\n\n"
        f"**Quick Answers:**\n"
        f"• **Main Signs:** {', '.join(details['simple_symptoms'][:2])}\n"
        f"• **Home Care:** {details['simple_precautions'][0]}\n"
        f"• **Vet Urgency:** {details['urgency_level']}\n\n"
        f"💬 *You can ask me: 'Explain symptoms simply', 'What should I NOT do?', 'Is it contagious to humans?', or 'What will the vet do?'*"
    )


def query_gemini_api(user_message: str, condition: str, disease_info: dict = None) -> str:
    """
    Calls Google Gemini REST API if GEMINI_API_KEY is available.
    Falls back gracefully if the API call fails or key is missing.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None

    try:
        import requests

        system_instruction = (
            "You are Dr. Paws / CanineDerm AI Assistant, a caring, reassuring, and knowledgeable veterinary assistant. "
            f"The user has uploaded a photo of their dog's skin, which was screened as: {condition}. "
            "Your job is to explain clinical descriptions, symptoms, precautions, and veterinary guidance in VERY SIMPLE, "
            "jargon-free language that any pet parent can understand. "
            "Never use dense medical jargon without translating it into everyday words (e.g., translate erythema to redness, alopecia to bald spots). "
            "Give practical, bulleted home care tips and always include a gentle reminder that this AI screening is educational and a licensed vet provides the definitive diagnosis."
        )

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": f"{system_instruction}\n\nUser Question: {user_message}"}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.4,
                "maxOutputTokens": 600
            }
        }
        headers = {"Content-Type": "application/json"}
        
        response = requests.post(url, json=payload, headers=headers, timeout=8)
        if response.status_code == 200:
            data = response.json()
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts and "text" in parts[0]:
                    return parts[0]["text"]
    except Exception as e:
        print(f"[AI Advisor] Gemini API query failed or timed out: {e}")
        
    return None


def get_ai_chat_response(user_message: str, condition: str = "General", disease_info: dict = None) -> str:
    """
    Main entry point for AI chatbot responses.
    Attempts Gemini API first (if key configured), with instant offline veterinary engine fallback.
    """
    if not user_message or not user_message.strip():
        return "Please ask a question about your dog's skin condition, symptoms, or precautions!"

    # 1. Try Gemini API if key is available
    gemini_resp = query_gemini_api(user_message, condition, disease_info)
    if gemini_resp and len(gemini_resp.strip()) > 10:
        return gemini_resp

    # 2. Seamless high-quality offline rule & knowledge engine fallback
    return generate_local_ai_response(user_message, condition, disease_info)
