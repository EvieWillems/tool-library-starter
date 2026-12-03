import math
from data.tools import tools
from llm import embed


def dot_product(a, b):
    total = 0
    for i in range(len(a)):
        total += a[i] * b[i]
    return total


def magnitude(vector):
    return math.sqrt(dot_product(vector, vector))


def cosine_similarity(a, b):
    return dot_product(a, b) / (magnitude(a) * magnitude(b))

def tool_to_text(tool):
    string_out = ""

    for t in tool.keys():
        if t != 'id':
            string_out += t + ': '
            string_out += str(tool[t]) + ', '

    return string_out

def build_store():

    list_out = []

    for tool in tools:
        text = tool_to_text(tool)
        vector = embed(text)
        list_out.append({"tool": tool, "text": text, "embedding": vector})

    return list_out



# print(tool_to_text(tools[0]))

# dig = embed("something to dig up my vegetable patch")
# fourteen = embed(tool_to_text(tools[14]))
# rototiller = embed("rototiller")

# print(cosine_similarity(fourteen, rototiller))

store = build_store()

def sort_by_cosine_similarity(tool_entry):
    return tool_entry[1]

def retrieve(question, k=3):
    embedded_question = embed(question)
    comparisons = enumerate([cosine_similarity(embedded_question,tool['embedding']) for tool in store])
    comparisons = sorted(comparisons,key=sort_by_cosine_similarity)
    return [[store[entry[0]],entry[1]] for entry in comparisons[-k:]]


# retrieved_list = retrieve('what can clean my car?',k=18)

# for entry in retrieved_list:
#     print([entry[0]['tool']['name'],entry[1]])
