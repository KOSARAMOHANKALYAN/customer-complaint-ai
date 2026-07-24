from agent.complaint_agent import run_complaint_agent

result = run_complaint_agent(
    complaint_text="The tablets in batch B2024 were found to be discolored and had a strange odor. Patient reported feeling sick after taking them.",
    product_name="Paracetamol 500mg",
    batch_number="B2024",
    customer_name="Ravi Kumar"
)

print("=" * 50)
print("Risk Level  :", result['risk_level'])
print("Category    :", result['category'])
print("Summary     :", result['ai_summary'])
print("Duplicate   :", result['duplicate_flag'])
print("Complete    :", result['is_complete'])
print("Missing     :", result['missing_fields'])
print("=" * 50)
print("CAPA:")
print(result['capa'])