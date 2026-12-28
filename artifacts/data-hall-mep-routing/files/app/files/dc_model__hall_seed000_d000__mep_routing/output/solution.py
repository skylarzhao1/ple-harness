import sys, ifcopenshell
OUT=sys.argv[1] if len(sys.argv)>1 else 'output/model.ifc'
F=ifcopenshell.file(schema='IFC4')
def guid(): return ifcopenshell.guid.new()
def loc(x=0,y=0,z=0): return F.create_entity('IfcLocalPlacement',RelativePlacement=F.create_entity('IfcAxis2Placement3D',Location=F.create_entity('IfcCartesianPoint',Coordinates=[float(x),float(y),float(z)])))
def box(w,d,h):
 pts=[F.create_entity('IfcCartesianPoint',Coordinates=[float(a),float(b)]) for a,b in [(0.,0.),(w,0.),(w,d),(0.,d),(0.,0.)]]
 p=F.create_entity('IfcArbitraryClosedProfileDef',ProfileType='AREA',OuterCurve=F.create_entity('IfcPolyline',Points=pts))
 return F.create_entity('IfcExtrudedAreaSolid',SweptArea=p,Position=F.create_entity('IfcAxis2Placement3D',Location=F.create_entity('IfcCartesianPoint',Coordinates=[0.,0.,0.])),ExtrudedDirection=F.create_entity('IfcDirection',DirectionRatios=[0.,0.,1.]),Depth=h)
def cyl(r,h):
 p=F.create_entity('IfcCircleProfileDef',ProfileType='AREA',Radius=r,Position=F.create_entity('IfcAxis2Placement2D',Location=F.create_entity('IfcCartesianPoint',Coordinates=[0.,0.])))
 return F.create_entity('IfcExtrudedAreaSolid',SweptArea=p,Position=F.create_entity('IfcAxis2Placement3D',Location=F.create_entity('IfcCartesianPoint',Coordinates=[0.,0.,0.])),ExtrudedDirection=F.create_entity('IfcDirection',DirectionRatios=[0.,0.,1.]),Depth=h)
def shape(s): return F.create_entity('IfcProductDefinitionShape',Representations=[F.create_entity('IfcShapeRepresentation',ContextOfItems=ctx,RepresentationIdentifier='Body',RepresentationType='SweptSolid',Items=[s])])
def add(o,svc):
 ps=F.create_entity('IfcPropertySet',GlobalId=guid(),OwnerHistory=hist,Name='Pset_DCM_Service',HasProperties=[F.create_entity('IfcPropertySingleValue',Name='Service',NominalValue=F.create_entity('IfcLabel',wrappedValue=svc))]);F.create_entity('IfcRelDefinesByProperties',GlobalId=guid(),OwnerHistory=hist,RelatedObjects=[o],RelatingPropertyDefinition=ps)
def prod(cls,n,ot,x,y,z,w,d,h,svc):
 pre='USERDEFINED' if cls=='IfcFurniture' else None;q=F.create_entity(cls,GlobalId=guid(),OwnerHistory=hist,Name=n,ObjectType=ot,PredefinedType=pre,ObjectPlacement=loc(x,y,z),Representation=shape(box(w,d,h))); rel.append(q);add(q,svc);return q
def terminal(cls,n,ot,x,y,z,r,h,svc):
 pre='USERDEFINED' if cls in ('IfcFireSuppressionTerminal','IfcUnitaryEquipment') else None;q=F.create_entity(cls,GlobalId=guid(),OwnerHistory=hist,Name=n,ObjectType=ot,PredefinedType=pre,ObjectPlacement=loc(x,y,z),Representation=shape(cyl(r,h)));rel.append(q);add(q,svc);return q
own=F.create_entity('IfcPersonAndOrganization',ThePerson=F.create_entity('IfcPerson',Identification='DCM'),TheOrganization=F.create_entity('IfcOrganization',Identification='MERIDIAN',Name='Meridian Data Center'))
app=F.create_entity('IfcApplication',ApplicationDeveloper=own.TheOrganization,Version='1',ApplicationFullName='DCM',ApplicationIdentifier='DCM');hist=F.create_entity('IfcOwnerHistory',OwningUser=own,OwningApplication=app,LastModifyingUser=own,LastModifyingApplication=app,ChangeAction='NOTDEFINED',CreationDate=0,LastModifiedDate=0)
ctx=F.create_entity('IfcGeometricRepresentationContext',ContextIdentifier='Body',ContextType='Model',CoordinateSpaceDimension=3,Precision=1e-5,WorldCoordinateSystem=F.create_entity('IfcAxis2Placement3D',Location=F.create_entity('IfcCartesianPoint',Coordinates=[0.,0.,0.])))
pr=F.create_entity('IfcProject',GlobalId=guid(),OwnerHistory=hist,Name='Hall',RepresentationContexts=[ctx],UnitsInContext=F.create_entity('IfcUnitAssignment',Units=[F.create_entity('IfcSIUnit',UnitType='LENGTHUNIT',Prefix='MILLI',Name='METRE')]))
si=F.create_entity('IfcSite',GlobalId=guid(),OwnerHistory=hist,Name='Site',CompositionType='ELEMENT',ObjectPlacement=loc());bu=F.create_entity('IfcBuilding',GlobalId=guid(),OwnerHistory=hist,Name='Data Hall 1',CompositionType='ELEMENT',ObjectPlacement=loc());st=F.create_entity('IfcBuildingStorey',GlobalId=guid(),OwnerHistory=hist,Name='FF 0',CompositionType='ELEMENT',ObjectPlacement=loc());F.create_entity('IfcRelAggregates',GlobalId=guid(),OwnerHistory=hist,RelatingObject=pr,RelatedObjects=[si]);F.create_entity('IfcRelAggregates',GlobalId=guid(),OwnerHistory=hist,RelatingObject=si,RelatedObjects=[bu]);F.create_entity('IfcRelAggregates',GlobalId=guid(),OwnerHistory=hist,RelatingObject=bu,RelatedObjects=[st]);rel=[]
# room background
prod('IfcSlab','Access floor','AccessFloor',0,0,0,27000,21000,35,'Architecture');prod('IfcSlab','Structural slab','StructuralSlab',0,0,-900,27000,21000,35,'Architecture')
for x in (500,26500):
 for y in (500,20500):prod('IfcColumn',f'COL{x}-{y}','Column',x-200,y-200,35,400,400,3565,'Structure')
rows=[('A',22,3000),('B',23,6000),('C',18,9000),('D',23,12000),('E',22,15000),('F',20,18000)]
for L,n,y in rows:
 for i in range(n):prod('IfcFurniture',f'RACK-{L}{i+1:02d}','Rack',3000+i*600,y-600,35,600,1200,2000,'Rack')
 prod('IfcBuildingElementProxy',f'CAC-{L}','Containment',2500,y+750,2100,14000,1400,55.5,'Containment')
 for j,x in enumerate((3000,9000,15000)):terminal('IfcUnitaryEquipment',f'CRAH-{L}{j+1}','CRAH',x,y+1500,35,300,1200,'CRAH')
for i,(x,y) in enumerate(((1000,2000),(26000,2000),(1000,19000),(26000,19000)),1):prod('IfcUnitaryEquipment',f'CRAH-{i:02d}','CRAH',x-600,y-450,35,1200,900,2000,'CRAH')
for i,(x,y) in enumerate(((3000,1000),(12000,20000),(15000,1000),(21000,20000),(24000,1000),(24000,20000)),1):prod('IfcElectricAppliance',f'PDU-{i:02d}','PDU',x-381,y-406,35,762,813,1959,'Power')
for i in range(63):terminal('IfcFireSuppressionTerminal',f'SPR-C-{i+1:02d}','Sprinkler',1500+(i%9)*3000,1500+(i//9)*3000,3560,75,15,'Fire')
for i in range(16):terminal('IfcFireSuppressionTerminal',f'SPR-A-{i+1:02d}','Sprinkler',1800+(i%8)*3000,4500+(i//8)*9000,1875,75,15,'Fire')
def seg(cls,n,ot,a,b,w,d,h,svc):
 x1,y1,z=a;x2,y2,z2=b;x=min(x1,x2);y=min(y1,y2);ww=w if x1==x2 else abs(x2-x1)+w;dd=d if y1==y2 else abs(y2-y1)+d;return prod(cls,n,ot,x-w/2 if x1==x2 else x,y-d/2 if y1==y2 else y,min(z,z2),ww,dd,h,svc)
for L,n,y in rows:seg('IfcCableCarrierSegment',f'CT-{L}','Tray',(2141.5,y+1000,2680),(25500,y+1000,2680),683,127,127,'Telecom');seg('IfcCableCarrierSegment',f'BW-{L}','Busway',(1864,y-1000,2850),(25500,y-1000,2850),128,147,147,'Power');seg('IfcPipeSegment',f'CHW-{L}','ChilledWater',(1584.15,y,-450),(25500,y,-450),168.3,168.3,168.3,'ChilledWater')
seg('IfcCableCarrierSegment','CT-SPINE','Tray',(1800,4000,2680),(1800,19000,2680),683,127,127,'Telecom');seg('IfcCableCarrierSegment','BW-SPINE','Busway',(1800,2000,3000),(1800,17000,3000),128,147,147,'Power')
seg('IfcCableCarrierSegment','CT-ENTRY','Tray',(0,10500,2680),(770,10500,2680),683,127,127,'Telecom');seg('IfcCableCarrierSegment','BW-ENTRY','Busway',(0,10500,3000),(1500,10500,3000),128,147,147,'Power');seg('IfcPipeSegment','CHW-ENTRY','ChilledWater',(0,10500,-450),(1200,10500,-450),168.3,168.3,168.3,'ChilledWater')
seg('IfcPipeSegment','CHW-MAIN','ChilledWater',(1500,3000,-450),(1500,18000,-450),168.3,168.3,168.3,'ChilledWater')
F.create_entity('IfcRelContainedInSpatialStructure',GlobalId=guid(),OwnerHistory=hist,RelatedElements=rel,RelatingStructure=st);F.write(OUT)
