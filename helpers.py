import requests

from flask import redirect, render_template, session
from functools import wraps
import PyPDF2
import re


def apology(message, code=400):
    """Render message as an apology to user."""

    def escape(s):
        """
        Escape special characters.

        https://github.com/jacebrowning/memegen#special-characters
        """
        for old, new in [
            ("-", "--"),
            (" ", "-"),
            ("_", "__"),
            ("?", "~q"),
            ("%", "~p"),
            ("#", "~h"),
            ("/", "~s"),
            ('"', "''"),
        ]:
            s = s.replace(old, new)
        return s

    return render_template("apology.html", top=code, bottom=escape(message)), code


def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function


def extract_text(file):
    """Get text from PDF"""
    reader = PyPDF2.PdfReader(file)
    text = ''
    for page in reader.pages:
        text += page.extract_text()

    return text


def extract_salary(text, key_value):
    """Get desired number from PDF"""
    pattern = rf"{key_value}\s+([\d,]+(?:\.\d{2})?)"
    match = re.search(pattern, text)

    if match:
        return match.group(1)

    else:
        print("Could not find the number after '{key_value}'")
        return None


def extract_gross(text, key_value):
    """Get specific number after 'BRUTO'"""
    # Escape keyword to handle special characters and make case-insensitive
    ## ChatGPT helped me with the pattern of this Regex
    pattern = rf"(?i){re.escape(key_value)}\s+\d+(?:,\d+)*\.?\d*\s+([\d,]+(?:\.\d+)?)"

    # Search for the pattern in the text
    match = re.search(pattern, text)

    if match:
        # Remove commas and convert to float
        number = match.group(1).replace(",", "")
        try:
            return float(number)
        except ValueError:
            print(f"Found match but could not convert to float: '{number}'")
            return None
    else:
        print(f"Could not find the second number after '{key_value}'")
        return None


def extract_irpf(text, key_value):
    """Get second desided number from PDF""" ## DDB helped me with the pattern on this search
    # Escape keyword and find pattern
    escaped_irpf = re.escape(key_value)
    pattern = rf"{escaped_irpf}\s+\d{{1,3}}(?:,\d{{3}})*(?:\.\d+)?\s+\d{{1,3}}(?:,\d{{3}})*(?:\.\d+)?\s+(\d{{1,3}}(?:\.\d+)?)(?:%)"
    match = re.search(pattern, text)
    if match:
        return match.group(1)
    else:
        print(f"Could not find the number after '{key_value}'")
        return None


def extract_date_info(text):
    # "Periodo de liquidación desde"
    ## This function is not in use by now and derived from same help from ChatGPT as source of first pattern
    pattern = r"Periodo de liquidación desde (\d{2})-(\d{2})-(\d{4})"
    match = re.search(pattern, text)

    if match:
        month = match.group(2)
        year = match.group(3)
        return month, year
    else:
        print("Could not find a date after 'Periodo de liquidación desde'")
        return None, None


def eur(value):
    """Format value as EUR."""
    return f"€{value:,.2f}"
