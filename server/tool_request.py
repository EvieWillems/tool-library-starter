


import json

from data.loans import loans
from data.tools import tools


def lookup_tool(id):
    for tool in tools:
        if tool['id'] == id:
            due_back = None
            for l in loans:
                if l['tool_id'] == id: due_back = l['returned_date']
            return {
                'id':id,'name':tool['name'],
                'available':tool['available'],
                'loan_period_days':tool['loan_period_days'],
                'due_back':due_back
            }



LOOKUP_TOOL_DEFINITION = {
    'type': 'function',
    'function': {
        'name': 'lookup_tool',
        'description': 'Get the current availability of a spicific tool, and what date it will become available (due_back) if applicable',
        'parameters': {
            'type': 'object',
            'properties': {
                'tool_id': {'type':'number','description':'The id of the tool whose status to check'},
            },
            'required':['tool_id'],
        },
    },
}

