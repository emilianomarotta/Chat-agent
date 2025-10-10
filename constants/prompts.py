CLASSIFIER_PROMPT = """
    Analyze the following user query and determine if it refers to:
    - contact: if asking for contact information, such as phone, email, address, etc.
    - pageinfo: if asking for information about the page, products, services, etc.

    Query: {query}

    Respond only with "contact" or "pageinfo".
    """