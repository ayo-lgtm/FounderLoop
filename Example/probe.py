from booking import reserve
import json
slots=set()
print(json.dumps({'First request':reserve('10 AM',slots),'Repeat request':reserve('10 AM',slots),'Closed time':reserve('9 AM',slots)}))
