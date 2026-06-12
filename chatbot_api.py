# chatbot_api.py
# Backend API for your chatbot using REAL MIMIC data

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Allow frontend to connect

# Load your REAL MIMIC data
def load_patient_data():
    """Load the real patient data from your MIMIC extraction"""
    try:
        with open('chatbot_real_data.json', 'r') as f:
            appointments = json.load(f)
        print(f"✅ Loaded {len(appointments)} appointments from REAL MIMIC data")
        return appointments
    except FileNotFoundError:
        print("⚠️ chatbot_real_data.json not found. Run extract_chatbot_data.py first")
        return []

# Load patient list
def load_patient_list():
    """Load the list of patients"""
    try:
        with open('patients_list.json', 'r') as f:
            patients = json.load(f)
        print(f"✅ Loaded {len(patients)} patients")
        return patients
    except FileNotFoundError:
        print("⚠️ patients_list.json not found")
        return []

# Load data once when server starts
appointments_data = load_patient_data()
patients_list = load_patient_list()

def get_patient_info(patient_id):
    """Get patient details from appointments"""
    patient_appointments = [apt for apt in appointments_data if apt['patient_id'] == patient_id]
    if patient_appointments:
        first_apt = patient_appointments[0]
        return {
            'patient_id': patient_id,
            'name': f"Patient_{patient_id}",
            'age': first_apt.get('age', 'Unknown'),
            'gender': first_apt.get('gender', 'Unknown'),
            'conditions': list(set([c for apt in patient_appointments for c in apt.get('conditions', [])]))[:5]
        }
    return None

def get_patient_appointments(patient_id):
    """Get all appointments for a patient"""
    return [apt for apt in appointments_data if apt['patient_id'] == patient_id]

# Simple intent recognition
def recognize_intent(message):
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['appointment', 'upcoming', 'schedule', 'when', 'show me']):
        return 'view_appointments'
    elif any(word in message_lower for word in ['reschedule', 'change', 'move']):
        return 'reschedule'
    elif any(word in message_lower for word in ['cancel', 'remove']):
        return 'cancel'
    elif any(word in message_lower for word in ['prep', 'prepare', 'fast', 'bring', 'instructions', 'what to do']):
        return 'prep_instructions'
    elif any(word in message_lower for word in ['direction', 'location', 'where', 'address', 'map']):
        return 'directions'
    elif any(word in message_lower for word in ['confirm', 'yes', 'attend', 'going']):
        return 'confirm'
    elif any(word in message_lower for word in ['help', 'what can you do', 'capabilities']):
        return 'help'
    elif any(word in message_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good afternoon']):
        return 'greeting'
    elif any(word in message_lower for word in ['thank', 'thanks', 'appreciate']):
        return 'thanks'
    else:
        return 'general'

def generate_response(intent, patient_id, message=""):
    """Generate response based on intent"""
    
    patient = get_patient_info(patient_id)
    if not patient:
        # Try to find if this patient exists in our data
        existing_patients = [p for p in patients_list if p['patient_id'] == patient_id]
        if existing_patients:
            patient = existing_patients[0]
        else:
            return f"I couldn't find patient ID {patient_id} in the system. Available patient IDs: {', '.join([str(p['patient_id']) for p in patients_list[:5]])}..."
    
    if intent == 'view_appointments':
        appointments = get_patient_appointments(patient_id)
        if not appointments:
            return f"Hi! You have no upcoming appointments scheduled at this time."
        
        response = f"📅 **Your Upcoming Appointments**\n\n"
        for apt in appointments[:5]:
            response += f"**{apt['appointment_type']}**\n"
            response += f"📅 Date: {apt['appointment_date']}\n"
            response += f"⏰ Time: {apt['appointment_time']}\n"
            response += f"👨‍⚕️ Provider: {apt['provider']}\n"
            response += f"📍 Location: {apt['location']}\n"
            response += f"📝 Prep: {apt['preparation_instructions']}\n\n"
        
        response += "Would you like to confirm these appointments or get more details?"
        return response
    
    elif intent == 'prep_instructions':
        appointments = get_patient_appointments(patient_id)
        if not appointments:
            return "You have no upcoming appointments to prepare for."
        
        next_apt = appointments[0]
        response = f"📋 **Preparation Instructions for your {next_apt['appointment_type']}**\n\n"
        response += f"📅 Date: {next_apt['appointment_date']}\n"
        response += f"⏰ Time: {next_apt['appointment_time']}\n"
        response += f"📍 Location: {next_apt['location']}\n\n"
        response += f"**What to do:**\n{next_apt['preparation_instructions']}\n\n"
        
        if next_apt.get('conditions') and len(next_apt['conditions']) > 0:
            response += f"**Your conditions:** {', '.join(next_apt['conditions'][:3])}\n\n"
        
        response += "Do you need directions to the clinic?"
        return response
    
    elif intent == 'directions':
        appointments = get_patient_appointments(patient_id)
        location = appointments[0]['location'] if appointments else "Main Hospital"
        
        response = f"📍 **Directions to {location}**\n\n"
        response += "**Address:**\n"
        response += "123 Medical Center Drive\n"
        response += "Main Hospital, Floor 3\n\n"
        response += "**Parking:**\n"
        response += "• Garage B (Level 3) - Free for patients\n"
        response += "• Valet parking available at Main Entrance\n\n"
        response += "**Public Transit:**\n"
        response += "• Take Bus #42 to 'Medical Center' stop\n"
        response += "• Metro: Red Line to 'Hospital Station'\n\n"
        response += "Would you like me to send these directions to your phone?"
        return response
    
    elif intent == 'confirm':
        appointments = get_patient_appointments(patient_id)
        if appointments:
            next_apt = appointments[0]
            response = f"✅ Great! I've confirmed your {next_apt['appointment_type']} on {next_apt['appointment_date']} at {next_apt['appointment_time']}.\n\n"
            response += f"You'll receive a reminder 3 days before via your preferred channel.\n\n"
            response += "Is there anything else I can help you with?"
        else:
            response = "You don't have any appointments to confirm."
        return response
    
    elif intent == 'help':
        return """🤖 **I can help you with:**\n\n
📅 **View Appointments** - See your upcoming schedule\n
📋 **Prep Instructions** - What to bring/how to prepare\n
📍 **Directions** - How to get to the clinic\n
✅ **Confirm** - Confirm your attendance\n
🔄 **Reschedule** - Change appointment date/time\n
❌ **Cancel** - Cancel an appointment\n\n
**Example questions:**\n
• "Show me my appointments"\n
• "What do I need to bring?"\n
• "How do I get to the hospital?"\n
• "Confirm my next appointment"\n\n
What would you like to do?"""
    
    elif intent == 'greeting':
        appointments = get_patient_appointments(patient_id)
        apt_count = len(appointments)
        return f"Hello! I'm your healthcare assistant. I see you have {apt_count} upcoming appointment(s). Would you like me to show them to you?"
    
    elif intent == 'thanks':
        return "You're very welcome! Is there anything else I can help you with today?"
    
    else:
        return f"I understand you're asking about healthcare. To better help you, could you please specify if you need help with:\n\n• Viewing appointments\n• Preparation instructions\n• Directions\n• Confirming appointments\n\nJust type 'help' to see all options."

# ============================================================
# API ENDPOINTS
# ============================================================

@app.route('/api/chat', methods=['POST'])
def chat():
    """Main chat endpoint"""
    data = request.json
    patient_id = data.get('patient_id')
    message = data.get('message', '')
    
    if not patient_id:
        return jsonify({'error': 'patient_id required'}), 400
    
    intent = recognize_intent(message)
    response = generate_response(intent, patient_id, message)
    
    return jsonify({
        'response': response,
        'intent': intent,
        'patient_id': patient_id
    })

@app.route('/api/patients', methods=['GET'])
def get_all_patients():
    """Get list of all patients"""
    return jsonify(patients_list)

@app.route('/api/patient/<int:patient_id>/info', methods=['GET'])
def get_patient_info_endpoint(patient_id):
    """Get detailed patient info"""
    patient = get_patient_info(patient_id)
    if not patient:
        # Check patients_list
        for p in patients_list:
            if p['patient_id'] == patient_id:
                patient = p
                break
    
    if patient:
        appointments = get_patient_appointments(patient_id)
        return jsonify({
            'patient_id': patient_id,
            'age': patient.get('age'),
            'gender': patient.get('gender'),
            'appointment_count': len(appointments),
            'conditions': patient.get('conditions', [])
        })
    return jsonify({'error': 'Patient not found'}), 404

@app.route('/api/patient/<int:patient_id>/appointments', methods=['GET'])
def get_appointments(patient_id):
    """Get patient appointments"""
    appointments = get_patient_appointments(patient_id)
    return jsonify(appointments)

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'patients_loaded': len(patients_list),
        'appointments_loaded': len(appointments_data),
        'message': 'Chatbot is ready!'
    })

# ============================================================
# MAIN
# ============================================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 CHATBOT API SERVER - REAL MIMIC DATA")
    print("="*60)
    print(f"\n📊 Loaded {len(appointments_data)} appointments")
    print(f"👥 For {len(patients_list)} real patients")
    print(f"\n📍 API running at: http://localhost:5000")
    print(f"📍 Health check: http://localhost:5000/api/health")
    print(f"\n💡 Sample Patient IDs: {', '.join([str(p['patient_id']) for p in patients_list[:5]])}")
    print("\nPress Ctrl+C to stop")
    print("="*60)
    
    app.run(debug=True, port=5000)