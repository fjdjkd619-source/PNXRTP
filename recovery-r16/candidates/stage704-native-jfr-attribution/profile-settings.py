"""Exact JDK profile base, explicitly enabled sampling/contended events. No app modifications."""
from pathlib import Path
import sys,xml.etree.ElementTree as ET
p=Path(sys.argv[1]);tree=ET.parse(p);root=tree.getroot()
events={e.get('name'):e for e in root.findall('event')}
rules={
 'jdk.ExecutionSample':{'enabled':'true','period':'10 ms'},
 'jdk.ObjectAllocationSample':{'enabled':'true','stackTrace':'true','throttle':'150/s'},
 'jdk.JavaMonitorEnter':{'enabled':'true','stackTrace':'true','threshold':'10 ms'},
 'jdk.ThreadPark':{'enabled':'true','stackTrace':'true','threshold':'10 ms'},
}
optional={
 'jdk.NativeMethodSample':{'enabled':'true','period':'20 ms'},
 'jdk.JavaMonitorWait':{'enabled':'true','stackTrace':'true','threshold':'10 ms'},
}
# Disable all unrelated standard events (including process command lines,
# initial environment / properties, file paths and network addresses).
# Only workload stacks, allocation estimates and explicit synchronization events retained.
for event in events.values():
    matches=[e for e in event.findall('setting') if e.get('name')=='enabled']
    assert len(matches)<=1
    setting=matches[0] if matches else ET.SubElement(event,'setting',name='enabled')
    setting.attrib.pop('control',None);setting.text='false'
for name,settings in {**rules,**{k:v for k,v in optional.items() if k in events}}.items():
    assert name in events,name
    event=events[name]
    for key,value in settings.items():
        matches=[e for e in event.findall('setting') if e.get('name')==key]
        assert len(matches)<=1,(name,key)
        setting=matches[0] if matches else ET.SubElement(event,'setting',name=key)
        setting.attrib.pop('control',None);setting.text=value
tree.write(p,encoding='utf-8',xml_declaration=True)
print('P121_STAGE704_PROFILE_SETTINGS',rules,sorted(set(events)&set(optional)))
