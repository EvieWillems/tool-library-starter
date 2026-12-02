import re

from data.tools import tools


def keyword_search(query):
    words = [word for word in re.split(r"\W+", query.lower()) if len(word) > 2]
    results = []
    for tool in tools:
        text = f"{tool['name']} {tool['description']}".lower()
        if any(word in text for word in words):
            results.append(tool)
    return results


print([tool["name"] for tool in keyword_search("Can I borrow a drill?")])
print([tool["name"] for tool in keyword_search("something to dig up my vegetable patch")])