import json
from django.http import HttpResponse 
def emp_data_jason_view(request):
    emp_data={
        'name':'shubh',
        'esal':18000,
        'ecity':'nagpur'
    }

    json_data=json.dumps(emp_data)
    return HttpResponse(json_data) 