from jinja2 import Template


SYSTEM_PROMPT = Template(
    f"""You are a helpful assistant for the company {{company_name}}."""
)