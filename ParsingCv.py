import base64
import io
import streamlit as st
import tempfile
import nltk
import tika
from tika import parser
# import cv2 
from pdf2image import convert_from_path
import re
import pandas as pd
import pdfplumber
from streamlit_lottie import st_lottie
import json
import phonenumbers
import spacy
nlp = spacy.load('en_core_web_lg')
nlp_sm = spacy.load('en_core_web_sm')

from spacy.matcher import Matcher
matcher = Matcher(nlp.vocab)
import os
#spacy
import spacy
from spacy.pipeline import EntityRuler
from spacy.lang.en import English
from spacy.tokens import Doc



#Data loading/ Data manipulation
import pandas as pd
import numpy as np
# !pip install jsonlines
# import jsonlines

#nltk
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
nltk.download(['stopwords','wordnet'])

import fitz  # for PDF processing
from PIL import Image

#antité ruler
skill_pattern_path = "Data/jz_skill_pattern.jsonl"
ruler = nlp.add_pipe("entity_ruler")
ruler.from_disk(skill_pattern_path)
nlp.pipe_names

#warning
import warnings 
warnings.filterwarnings('ignore')



def download_link(data, filename, format):
    if format == "csv":
        content = data.to_csv(index=False)
        mime = "text/csv"
    elif format == "xlsx":
        content = data.to_excel(index=False)
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        return ""

    b64 = base64.b64encode(content.encode()).decode()
    href = f'<a href="data:{mime};base64,{b64}" download="{filename}.{format}">Click here to download the {format.upper()} file</a>'
    return href

pdf_name = ""
# new function
def ParsingCv1():
    st.title("PDF Resume Parser")

    # Upload PDF file
    uploaded_file = st.file_uploader("Choose a CV (PDF only)", type="pdf")
    if uploaded_file is not None:
        global pdf_name
        pdf_name = os.path.splitext(uploaded_file.name)[0]  # Extract file name

        if st.button('Show Cv'):
            st.write('Showing candidate''s cv...')
            show_pdf(uploaded_file)

        if st.button('Parser'):
            with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
                tmp_file.write(uploaded_file.read())
                pdf_path = tmp_file.name
                text, text_forname = extract_text(pdf_path)
                parsed_content = parse_content(text, text_forname,pdf_name)
                st.subheader("Parsed Content")

                extract_and_display_image(pdf_path)
                df = pd.DataFrame(parsed_content.items(), columns=["Category", "Content"])

                # Format the links and set the content alignment
                for idx, row in df.iterrows():
                    if row["Category"] in ["GitHub", "LinkedIn"]:
                        clickable_link = f'<a href="{row["Content"]}" target="_blank" style="color: blue; text-decoration: underline;">{row["Content"]}</a>'
                        df.at[idx, "Content"] = clickable_link
                    elif row["Category"] in ["Email"]:
                        clickable_link = f'<a href="mailto:{row["Content"]}" target="_blank" style="color: blue; text-decoration: underline;">{row["Content"]}</a>'
                        df.at[idx, "Content"] = clickable_link

                # Display the styled DataFrame as a table
                styled_df = df.style.set_properties(**{'text-align': 'left'})
                st.write(styled_df.to_html(escape=False), unsafe_allow_html=True)
                # Display the download button 
        
                st.markdown(download_link(df, pdf_name, "csv"), unsafe_allow_html=True)
                 
                   # st.download_button(label="Download CSV", data=download_link(df, file_name, "csv"), file_name=namelink+".csv")   

def extract_and_display_image(pdf_path):
    pdf_file = fitz.open(pdf_path)
    
    first_image = None

    # Get the first page
    if pdf_file.page_count > 0:
        page = pdf_file[0]
        image_list = page.get_images(full=True)
        
        if image_list:
            xref = image_list[0][0]
            base_image = pdf_file.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            first_image = Image.open(io.BytesIO(image_bytes))
    
    pdf_file.close()

    if first_image:
        resized_image = first_image.resize((320, 350))
        first_image.save(open(f"CV_image/{name}.{image_ext}", "wb"))

        st.image(resized_image, caption="Extracted CV Image", use_column_width=False)
    else:
        st.warning("No images found in the PDF.")

def extract_text(path):
  import os
  os.environ['PATH'] += ':/usr/bin:/usr/local/bin:/usr/local/poppler/bin'  
  tika.initVM()
  file = path
  file_data = parser.from_file(file)
  text = file_data['content']
  
  with pdfplumber.open(file) as pdf:
    text1 = ""

    # Parcours toutes les pages du fichier PDF
    for page in pdf.pages:
        # Extrait le texte de la page et l'ajoute à la chaîne 'texte_extrait'
        text1 += page.extract_text()
        
  return text, text1
  
name=""
def parse_content(text, text_forname,pdf_name):
    global name 
    # Extract name
    name = extract_name(text_forname,pdf_name)
    parsed_content = {"Name": name}

    # Extract email
    email = get_email_addresses(text)
    parsed_content["Email"] = email

    # Extract github
    github = extract_github_links(text)
    parsed_content["GitHub"] = github

    # Extract LinkedIn
    linkedIn= extract_linkedin_links(text)
    parsed_content["LinkedIn"] = linkedIn
    

    # Extract phone number
    phone_number = extract_phone_numbers(text)
    
    if len(phone_number) <= 15:
        parsed_content["Phone Number"] = phone_number
        
    #text= modif(text)
    text= modif(text)
    

    Keywords = ["profile",
                "education",
                "summary",
                "accomplishments",
                "activities",
                "qualifications",
                "experience",
                "interests",
                "skills",
                "achievements",
                "publication",
                "certifications",
                "workshops",
                "projects",
                "internships",
                "trainings",
                "hobbies",
                "overview",
                "objective",
                "jobs",
                "clubs",
                "languages",
                "other",
                "contact"

                ]

    # Extract content by category
    content = {}
    indices = []
    keys = []
    for key in Keywords:
        
        try:
            if key != "":
                content[key] = text[text.index(key) + len(key):]
                indices.append(text.index(key))
                keys.append(key)
        except:
            pass
    # Sorting the indices
    zipped_lists = zip(indices, keys)
    sorted_pairs = sorted(zipped_lists)
    tuples = zip(*sorted_pairs)
    print(tuples)
    indices, keys = [list(tuple) for tuple in tuples]

    # Keeping the required content and removing the redundant part
    content = []
    for idx in range(len(indices)):
        if idx != len(indices) - 1 :
            content.append(text[indices[idx]: indices[idx + 1]])
        else:
            content.append(text[indices[idx]:])
    # Removing the keyword from the extracted content
    for idx, key in enumerate(keys):
        content[idx] = content[idx].replace(key, '', 1).strip()

    for i in range(len(indices)):
        if keys[i] == 'skills':
            open_skill = open_skills() 
            parsed_content[keys[i]] = extract_skills(text,open_skill)

        else:
            parsed_content[keys[i]] = content[i]

    return parsed_content
    

def extract_pdf_name(text):
    text= text.lower()
    replacements = ["cv", "resume", "mon", "my", "_", "-", "."]
    for replacement in replacements:
        text = text.replace(replacement, " ")
    text = text.strip().title()
    print(text)
     
    if text:
        return text
    else:
        return None
    
def extract_name(text, pdf_name):
    nlp_text = nlp(text)
    full_names = []
    current_name = []
    gh = extract_github_links(text)
    ld = extract_linkedin_links(text)
    m = get_email_addresses(text)
    for token in nlp_text:
        if token.ent_type_ == 'PERSON' and token.text not in [gh, ld, m]:
            current_name.append(token.text)
        elif current_name:
            if len(current_name) == 2 or len(current_name) == 3 or len(current_name) == 4:
                full_names.append(' '.join(current_name))
            current_name = []
            
    if full_names:
        return full_names[0].title()
    else:
        return extract_pdf_name(pdf_name)


def get_email_addresses(texte):
    r = re.compile(r'[\w\.-]+@[\w\.-]+')
    liste_emails = r.findall(texte)
    emails_valides = []
    for email in liste_emails:
        if email.endswith(('.com', '.tn','.org','.net','.fr')):
            emails_valides.append(email)
            emails_valides = list(set(emails_valides))
    ch=""
    for mot in emails_valides:
        ch=ch+mot
    
    return (ch)


def extract_linkedin_links(text):
    # Regular expression to match URLs
    url_pattern = r'\b\S+(?:[^\s.,>)\];\'\"!?])'

    # Find all URLs in the text
    urls = re.findall(url_pattern, text)

    # Filter LinkedIn links from the list of URLs and keep only unique ones
    unique_linkedin_links = set(url for url in urls if "linkedin.com" in url)

    # Concatenate the unique links into a single string
    ch = "".join(unique_linkedin_links)

    return ch

def extract_github_links(text):
    # Regular expression to match URLs
    url_pattern = r'\b\S+(?:[^\s.,>)\];\'\"!?])'

    # Find all URLs in the text
    urls = re.findall(url_pattern, text)

    # Filter GitHub links from the list of URLs and keep only unique ones
    unique_github_links = set(url for url in urls if "github.com" in url)

    # Concatenate the unique links into a single string
    ch = "".join(unique_github_links)

    return ch


def extract_phone_numbers(text):
    phone_numbers = []
    for match in phonenumbers.PhoneNumberMatcher(text, "None"):  # Replace "IN" with your country code if needed
        phone_number = phonenumbers.format_number(match.number, phonenumbers.PhoneNumberFormat.E164)
        phone_numbers.append(phone_number)
        
    
    
    if len(phone_numbers) == 0:
      # Define the regex pattern for a phone number with 8 digits
     
        phone_number_pattern =  r'\b\d{2}\s?\d{3}\s?\d{3}\b|\b\d{8}\b'
      # Find all matches using the regex pattern
        phone_numbers = re.findall(phone_number_pattern, text)
    
    ch=""
    for l in phone_numbers:
        ch=ch+str(l)
    
    return ch

"""def extract_skills(text):
  data = pd.read_csv('Data/dataset.csv')
  data.head()


  skills = []
  for skill in unique_skills(get_skills(text.lower())):
      skills.append(skill.lower())
  return skills


def get_skills(text):
    doc = nlp(text)
    myset = []
    subset = []
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            subset.append(ent.text)
    myset.append(subset)
    return subset


def unique_skills(x):
    return list(set(x))
""" 
def extract_skills(description, skills):
    extracted_skills = []
    skills = [skill.strip().lower() for skill in skills[0].split(',')]
    pattern = r'\b(?:' + '|'.join(re.escape(skill) for skill in skills) + r')\b'
    matches = re.findall(pattern, description.lower())
    for match in matches:
        if match not in extracted_skills:
            extracted_skills.append(match)
   
    if '' in extracted_skills:
        extracted_skills.remove('')
    extracted_skills=" | ".join(extracted_skills)
    ch=''
    for m in extracted_skills:
        ch+=m
    return ch

def open_skills():
  file_path = 'Data/final_skills.txt'
  # Open the file in read mode
  with open(file_path, 'r') as file:
      # Read the lines of the file
      lines = file.readlines()
  skills_set = [line.strip() for line in lines]
  
  return skills_set

def modif(text):
    text = text.replace("\n", " ")
    text = text.replace("[^a-zA-Z.#-]", " ")
    re.sub('\W+', '', text)
    text = text.lower()
    return text


def show_pdf(file):
    # Read the contents of the file
    pdf_bytes = file.read()

    # Encode the PDF content as a base64 string
    base64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')

    # Generate the HTML code to display the PDF
    pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="1000" type="application/pdf"></iframe>'

    # Display the PDF in the app
    st.markdown(pdf_display, unsafe_allow_html=True)

    
    
def ParsingCv():
    with open('parser.json') as f:
        lottie_json = json.load(f)

    # Create two columns
    col1, col2 = st.columns(2)

    # Display image in the first column
    with col1:
        st_lottie(lottie_json,height=500)
    with col2:
        ParsingCv1()
# ParsingCv()