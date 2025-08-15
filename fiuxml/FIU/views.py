import csv
import xml.etree.ElementTree as ET
from django.shortcuts import render
from django.http import HttpResponse
from .forms import UploadCSVForm

from xml.dom import minidom

# Pretty print with XML declaration



def csv_to_nested_xml_view(request):
    if request.method == 'POST':
        form = UploadCSVForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['file']
            decoded_file = csv_file.read().decode('utf-8').splitlines()
            reader = csv.DictReader(decoded_file)
            reader.fieldnames = [h.strip() for h in reader.fieldnames]
            print("Cleaned fieldnames:", reader.fieldnames)


            rows = list(reader)
            if not rows:
                return HttpResponse("Empty CSV file", status=400)

            # Use the first row for report-level metadata
            first_row = rows[0]

            root = ET.Element("report")
            ET.SubElement(root, "schema_version").text = first_row['Report Schema Version']
            ET.SubElement(root, "rentity_id").text = first_row['Report Entity ID']
            ET.SubElement(root, "rentity_branch").text = first_row['Branch']
            ET.SubElement(root, "submission_code").text = first_row['Submission Code']
            ET.SubElement(root, "report_code").text = first_row['Report Code']
            ET.SubElement(root, "entity_reference").text = first_row['Entity Reference']
            ET.SubElement(root, "report_date").text = first_row['Report Date']
            ET.SubElement(root, "currency_code_local").text = first_row['Currency']
            ET.SubElement(root, "reporting_user_code").text = first_row['Reporting User']
            
            
            # Add each transaction
            for row in rows:
                if not any(cell and str(cell).strip() for cell in row.values()):
                    continue
                tx = ET.SubElement(root, "transaction")

                ET.SubElement(tx, "transactionnumber").text = row['Transaction Number']
                print("Row keys:", list(row.keys()))
                ET.SubElement(tx, "internal_ref_number").text = row['Internal Ref No']
                ET.SubElement(tx, "agent_name").text = row['Agent Name']
                ET.SubElement(tx, "transaction_description").text = row['Transaction Description']
                ET.SubElement(tx, "date_transaction").text = row['Transaction Date']
                ET.SubElement(tx, "late_deposit").text = str(row['Late Deposit']).lower()
                ET.SubElement(tx, "date_posting").text = row['Posting Date']
                ET.SubElement(tx, "value_date").text = row['Value Date']
                ET.SubElement(tx, "transaction_type_code").text = row['Transaction Type']
                ET.SubElement(tx, "transmode_code").text = row['Transfer Mode']
                ET.SubElement(tx, "amount_local").text = row['Amount (TZS)']
                ET.SubElement(tx, "transaction_status").text = row['Transaction Status']

                # Nested involved parties
                involved = ET.SubElement(tx, "involved_parties")
                party = ET.SubElement(involved, "party")
                ET.SubElement(party, "role").text = row.get('Party Role', 'B')

                account = ET.SubElement(party, "account")
                ET.SubElement(account, "institution_name").text = row['Institution Name']
                ET.SubElement(account, "swift").text = row['SWIFT Code']
                ET.SubElement(account, "institution_country").text = row['Institution Country']
                ET.SubElement(account, "collection_account").text = str(row['Is Collection Account']).lower()
                ET.SubElement(account, "account_category").text = row['Account Category']
                ET.SubElement(account, "account").text = row['Account Number']
                ET.SubElement(account, "currency_code").text = row['Account Currency']
                ET.SubElement(account, "account_name").text = row['Account Name']
                ET.SubElement(account, "account_type").text = row['Account Type']
                ET.SubElement(account, "beneficiary").text = row['Beneficiary']

                ET.SubElement(party, "funds_code").text = row['Funds Code']
                ET.SubElement(party, "country").text = row['Beneficiary Country']
                ET.SubElement(party, "reason").text = row['Payment Reason']
                ET.SubElement(party, "comments").text = row['Transaction Comment']

                # Transaction-level comment
                ET.SubElement(tx, "comments").text = row['Transaction Comment']

            # Generate XML
            rough_string = ET.tostring(root, encoding='utf-8')
            reparsed = minidom.parseString(rough_string)
            xml_data = reparsed.toprettyxml(indent="  ", encoding="UTF-8")

            response = HttpResponse(xml_data, content_type='application/xml')
            response['Content-Disposition'] = 'attachment; filename="fiu_report.xml"'
            return response
    else:
        form = UploadCSVForm()

    return render(request, 'FIU.html', {'form': form})
