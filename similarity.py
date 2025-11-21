import base64
import io
import re
import streamlit as st
# import PyPDF2
import spacy
from sentence_transformers import SentenceTransformer, util
import tika
from tika import parser
nlp = spacy.load('en_core_web_sm')
from spacy.matcher import Matcher
from streamlit_lottie import st_lottie
import json
matcher = Matcher(nlp.vocab)
import streamlit as st
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from ParsingCv import get_email_addresses
import os 



def read_pdf(path):
  import os
  os.environ['PATH'] += ':/usr/bin:/usr/local/bin:/usr/local/poppler/bin'  
  tika.initVM()
  file = path
  file_data = parser.from_file(file)
  text = file_data['content']
  return text


def preprocess(cv):
    cv = cv.replace("\n"," ")
    cv = cv.replace("[^a-zA-Z0-9]", " ")
    re.sub('\W+','', cv)
    cv = cv.lower()
    return cv

def extract_skills(description, skills):
    extracted_skills = []
    skills = [skill.strip().lower() for skill in skills[0].split(',')]
    pattern = r'\b(?:' + '|'.join(re.escape(skill) for skill in skills) + r')\b'
    matches = re.findall(pattern, description.lower())
    for match in matches:
        if match not in extracted_skills:
            extracted_skills.append(match)
    return extracted_skills

def open_skills():
  file_path = 'Data/final_skills.txt'
  # Open the file in read mode
  with open(file_path, 'r') as file:
      # Read the lines of the file
      lines = file.readlines()
  skills_set = [line.strip() for line in lines]
  return skills_set


def calculate_similarity(cv, jd):
  skills_set = open_skills()
  skill_set = ' '.join(extract_skills(cv, skills_set))
  skill_job = ' '.join(extract_skills(jd, skills_set))
  # Charger un modèle de SentenceTransformer pré-entraîné
  model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

  # Obtenir les embeddings pour les deux textes
  embedding1 = model.encode(skill_set, convert_to_tensor=True)
  embedding2 = model.encode(skill_job, convert_to_tensor=True)

  # Calculer la similarité cosinus entre les embeddings
  cosine_score = util.pytorch_cos_sim(embedding1, embedding2)

  # Convertir le tenseur en nombre flottant simple pour obtenir un score compris entre -1 et 1
  similarity_score = cosine_score.item()

  # Convertir le score en un pourcentage (score entre 0 et 100)
  similarity_percentage = similarity_score  * 100

  # Afficher le résultat
  return similarity_percentage



def rank_cvs(cvs, jd):
    ranked_cvs = []
    for cv in cvs:
        text = read_pdf(cv)
        text = preprocess(text)
        similarity = calculate_similarity(text, jd)
        ranked_cvs.append((cv.name, similarity))
    ranked_cvs = sorted(ranked_cvs, key=lambda x: x[1], reverse=True)
    return ranked_cvs


def get_candidate_email(cv_text):
    # Use regular expressions to find email addresses in the CV text
    email_pattern = r'\S+@\S+'
    
    # Find all matches in the text
    email_matches = re.findall(email_pattern, cv_text)
    
    # Clean up the extracted email addresses
    cleaned_emails = [email.strip() for email in email_matches]
    
    return cleaned_emails
  
# def send_emails(selected_candidates, EMAIL_SUBJECT, EMAIL_MESSAGE):
#     # Paramètres du serveur SMTP
#     smtp_server = "smtp.gmail.com"
#     smtp_port = 465
#     smtp_username = "selimajmal18@gmail.com"
#     smtp_password = "qcuuqwkcafifvuoc"

#     # Configuration du message
#     # Removed subject and message setup from here

#     # Connexion au serveur SMTP
#     server = smtplib.SMTP(smtp_server, smtp_port)
#     server.starttls()

#     try:
#         server.login(smtp_username, smtp_password)

#         for candidate_email in selected_candidates:
#             print(f"Sending email to: {candidate_email}")  # Debug print
#             msg = MIMEMultipart()
#             msg["From"] = smtp_username
#             msg["To"] = candidate_email
#             msg["Subject"] = EMAIL_SUBJECT  # Use the provided subject parameter

#             msg.attach(MIMEText(EMAIL_MESSAGE, "plain"))  # Use the provided message parameter

#             # Envoi de l'e-mail
#             server.sendmail(smtp_username, candidate_email, msg.as_string())

#         print("All emails sent successfully.")  # Debug print

#     except Exception as e:
#         print(f"An error occurred while sending emails: {e}")  # Debug print

#     finally:
#         server.quit()
sub = "Confirmation de sélection"
message = "Cher(e) candidat(e),\n\nFélicitations ! Votre candidature a été acceptée pour le poste sélectionné."  
import smtplib
import ssl
from email.message import EmailMessage
import smtplib
import ssl
from email.message import EmailMessage
def clean_email(email):
    # Remove special characters and whitespace
    cleaned_email = email.strip().replace('\uf0e0', '').encode('utf-8').decode('ascii', 'ignore')
    return cleaned_email

def send_emails(email_list, sub, message):
    # Define email sender and password
    email_sender = 'selimajmal18@gmail.com'
    email_password = 'qcuuqwkcafifvuoc'

    # Create an EmailMessage object
    em = EmailMessage()
    em['From'] = email_sender
    em['Subject'] = sub
    em.set_content(message)

    # Add SSL (layer of security)
    context = ssl.create_default_context()

    # Log in and send emails
    with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as smtp:
        smtp.login(email_sender, email_password)

        for email in email_list:
            cleaned_email = clean_email(email)  # Clean the email address
            em['To'] = cleaned_email

            try:
                smtp.send_message(em)
            except UnicodeEncodeError:
                # Handle UnicodeEncodeError by encoding the message and subject manually
                em['Subject'] = sub.encode('utf-8')
                em.set_content(message.encode('utf-8'))
                smtp.send_message(em)


def similarity1():
    st.title('CV Ranker')

    # Upload job description and CVs
    job_description_file = st.file_uploader('Upload the job description (PDF only)', type='pdf')
    cv_files = st.file_uploader('Upload one or more CVs (PDF only)', type='pdf', accept_multiple_files=True)

    # Set number of CVs to show
    num_cvs_to_show = st.number_input('Enter the number of CVs to show', min_value=1, value=10, step=1)

    with st.form("ranking_form"):

        if job_description_file is not None and cv_files is not None:
            job_description_text = read_pdf(job_description_file)
            st.write('Ranking CVs...')

            # Rank CVs and display results
            ranked_cvs = rank_cvs(cv_files, job_description_text)[:num_cvs_to_show]
            if st.form_submit_button("Rank"):

            # Display ranked CVs
             for i, (cv_name, similarity) in enumerate(ranked_cvs):
                st.write(f'{i + 1}. {cv_name} (similarity score: {similarity:.2f})')

            st.write('Select candidates for email:')
            selected_candidates = []  # Store selected candidates' information
            for i, (cv_name, similarity) in enumerate(ranked_cvs):
                cv_file_path = os.path.join('C:\\Users\\lenovo\\Desktop\\parser_CV\\UploadedFIles', cv_name)
                
                with open(cv_file_path, 'rb') as cv_file:
                    cv_text = read_pdf(cv_file)
                extracted_emails = get_email_addresses(cv_text)
                print("Extracted emails:", extracted_emails) 
                if st.checkbox(f'Select {extracted_emails} for email', key=f'email_{i}'):
                    selected_candidates.append((get_candidate_email(cv_text), cv_text))  # Store selected candidates' information

            if st.form_submit_button("Send Emails") and selected_candidates:
               for candidate_email, cv_text in selected_candidates:
                 send_emails(candidate_email, sub, message)
               st.success('Emails sent successfully!')

        else:
            st.error('Please upload the job description and at least one CV.')

def show_pdf(file):
    # Read the contents of the file
    pdf_bytes = file.read()

    # Encode the PDF content as a base64 string
    base64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')

    # Generate the HTML code to display the PDF
    pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="1000" type="application/pdf"></iframe>'

    # Display the PDF in the app
    st.markdown(pdf_display, unsafe_allow_html=True)


    
def similarity():
    with open('similarity.json') as f:
        lottie_json = json.load(f)

    # Create two columns
    col1, col2 = st.columns(2)

    # Display image in the first column
    with col1:
        st_lottie(lottie_json,height=500)
    with col2:
        similarity1()
        
    
# similarity()