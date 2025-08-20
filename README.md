# DataExtractor
    #### Video Demo:  https://youtu.be/ly7ET8ddMmI
    #### Description: Extract data from a PDF by searching matches and numbers close to them

# Introduction
This is the final project for Harvard X program CS50X, 'Introduction to Computer Science'. This would be my second programming course, I was able to finish CS50P back in december 2022. So two full years later, was finally able to go through CS50X.
#

## Table of contents
* [Libraries](#libraries)
* [Documentation](#documentation)
* [General info](#general-info)
* [Why this idea?](#awhy-this-idea)
* [Demo file and implementation details](#demo-file-and-implementation-details)
* [Project status](#project-status)
* [Demo!]
#
## Libraries
The following libraries has been used for this project:
- cs50
- Flask
- Flask-Session
- pytz
- requests
- PyPDF2
- re
#

## Documentation
This is the official documentation from libraries used to develop the project:

PyPDF2
https://pypdf2.readthedocs.io/en/3.x/index.html

Flask
https://flask.palletsprojects.com/en/stable/

#
## General info
This project was built to get specific data from PDF files and manipulate in bulk. Current first version only expects specific strings for my personal use, though plan to update and allow for entering custom values.
#
## Why this idea?
A few years ago I moved abroad and set for new adventures, in a new country. Then got a job and things started to move forward. With it, new taxes came to life so I had to dig into income taxes and the like.
Each month would be a different surprise, and for this I wanted to be able to trace back a few years with my PDF payslips. In order to avoid manual labor, I developed a tool that would bulk upload a set of files, and get the same value from each. In my use: gross and net salary, along with the income tax percentaje for the month.
#
## Features
- Upload several PDF files
- Get extracted specific values
- Stored on a db for tracking
#
## Demo file and implementation details
For now, this project is on diapers. It can be a bit cumbersome to handle all posible scenarios when it comes to extracting data from a PDF file, though should not be a big deal to offer an input field and look for values that are close a specific word, as this was my need.

A very simple PDF, and an extracted version could be like:

```
Some companie INC
Payslip	Period may 2024


Employee name	John Doe

TOTAL BRUTO 	141	10,000.00
Retencion IRPF dinerario 	129	10,000.00	30%	7000


LIQUIDO A PERCIBIR	7,000.00
```

In so many ways, this is how my company sends me the payslips. So currently my app is looking for the text on that sample. Will look for "TOTAL BRUTO" and extract the second number after it, this is the gross salary.

Then same for "Retencion IRPF dinerario" and search for the third number in order of appearance.

Finally, search for "LIQUIDO A PERCIBIR" and grab the number next to it.

Getting the RegEx patterns right was a bit tricky, and I received help from DDB and ChatGPT just to fix some errors or undesired behaviors. Learned here that just using Chat bots won't cut it, and you know at least have a clue of what you are doing.

Tested different ways and the last one to be finished turned out to be more useful and handles more scenarios, so a future update would be to be consistent accross all funcions.
Here is a snippet of a RegEx:

```
def extract_gross(text, key_value):
    """Get specific number after 'BRUTO'"""
    # Escape keyword to handle special characters and make case-insensitive
    ## ChatGPT helped me with the pattern of this Regex
    pattern = rf"(?i){re.escape(key_value)}\s+\d+(?:,\d+)*\.?\d*\s+([\d,]+(?:\.\d+)?)"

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
```

Finally the most hard to get working was the one with the "IRPF" value, as I couldn't get it to work:
```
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
```

# Project status
Had limited time to finish this before EOY and since I started this by end of 2023, part of the psets wouldn't be transferred to 2025, hence needed to finish this pronto!

A more neat version should inclue more options in the UI to delete entries, have some JS to have actions as calculate things with captured data, etc.

**Nice features to add as well:**
- Enable for SSO login and allow accessing via Gmail, Outlook, etc
- Ability to convert extracted data from the PDF into an Excel / Google Sheet and send it via email
- Have calculations accross columns

#

## Demo
And finally, a demo, yaaay! :P
[Demo time!](https://youtu.be/ly7ET8ddMmI)
