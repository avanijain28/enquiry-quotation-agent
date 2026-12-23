# Enquiry to Quotation Agent

A small demo that turns a customer's message into a draft quotation.

An LLM (via the Groq API) reads the product names and quantities from the message.
Python then checks stock in `inventory.csv` and calculates the total, so the
arithmetic does not depend on the model.

## Run
    pip install -r requirements.txt
    $env:GROQ_API_KEY="your_key"    # Windows PowerShell
    python app.py

## Example
    Customer enquiry: I need 5 chairs and 20 tables

The inventory data is sample data.
