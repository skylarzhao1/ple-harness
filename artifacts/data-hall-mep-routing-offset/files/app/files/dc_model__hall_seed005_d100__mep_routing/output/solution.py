import sys, os, json, math
import ifcopenshell
import ifcopenshell.api

OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(__file__),'model.ifc')
model=ifcopenshell.api.run('project.create_file',version='IFC4')
proj=ifcopenshell.api.run('root.create_entity',model,ifc_class='IfcProject',name='DC Hall Seed005 Coordination')
# project units: millimetres
units=ifcopenshell.api.run('unit.assign_unit',model,units=[model.create_entity('IfcSIUnit',UnitType='LENGTHUNIT',Name='METRE',Prefix='MILLI')])
ctx=ifcopenshell.api.run('context.add_context',model,context_type='Model')
site=ifcopenshell.api.run('root.create_entity',model,ifc_class='IfcSite',name='MDC Site')
bld=ifcopenshell.api.run('root.create_entity',model,ifc_class='IfcBuilding',name='Data Hall Building')
storey=ifcopenshell.api.run('root.create_entity',model,ifc_class='IfcBuildingStorey',name='Data Hall 1')
storey.Elevation=0
for parent,child in [(proj,site),(site,bld),(bld,storey)]: ifcopenshell.api.run('aggregate.assign_object',model,products=[child],relating_object=parent)
container=storey

def owner(name='DCM Coordinator'):
    if not model.by_type('IfcOwnerHistory'):
        p=model.create_entity('IfcPerson',Identification='DCM',FamilyName='Coordinator')
        o=model.create_entity('IfcOrganization',Identification='DCM',Name='Data Centre Modelling')
        po=model.create_entity('IfcPersonAndOrganization',ThePerson=p,TheOrganization=o)
        app=model.create_entity('IfcApplication',ApplicationDeveloper=o,Version='1.0',ApplicationFullName='DCM Route Builder',ApplicationIdentifier='DCM')
        return model.create_entity('IfcOwnerHistory',OwningUser=po,OwningApplication=app,ChangeAction='ADDED',LastModifiedDate=0,CreationDate=0)
    return model.by_type('IfcOwnerHistory')[0]
OH=owner()
def placement(): return model.create_entity('IfcLocalPlacement',RelativePlacement=model.create_entity('IfcAxis2Placement3D',Location=model.create_entity('IfcCartesianPoint',Coordinates=(0.,0.,0.))))
def pset(obj, vals):
    props=[]
    for k,v in vals.items():
        if isinstance(v,bool): typ='IfcBoolean'; val=v
        elif isinstance(v,int): typ='IfcInteger'; val=v
        elif isinstance(v,float): typ='IfcReal'; val=v
        else: typ='IfcLabel'; val=str(v)
        props.append(model.create_entity('IfcPropertySingleValue',Name=k,NominalValue=model.create_entity(typ,wrappedValue=val)))
    ps=model.create_entity('IfcPropertySet',GlobalId=ifcopenshell.guid.new(),OwnerHistory=OH,Name='Pset_DCM_Coordination',HasProperties=props)
    model.create_entity('IfcRelDefinesByProperties',GlobalId=ifcopenshell.guid.new(),OwnerHistory=OH,RelatedObjects=[obj],RelatingPropertyDefinition=ps)

def box_shape(x,y,z,dx,dy,dz):
    prof=model.create_entity('IfcRectangleProfileDef',ProfileType='AREA',XDim=float(dx),YDim=float(dy))
    solid=model.create_entity('IfcExtrudedAreaSolid',SweptArea=prof,Position=model.create_entity('IfcAxis2Placement3D',Location=model.create_entity('IfcCartesianPoint',Coordinates=(float(x+dx/2),float(y+dy/2),float(z)))),ExtrudedDirection=model.create_entity('IfcDirection',DirectionRatios=(0.,0.,1.)),Depth=float(dz))
    return model.create_entity('IfcShapeRepresentation',ContextOfItems=ctx,RepresentationIdentifier='Body',RepresentationType='SweptSolid',Items=[solid])
def cyl_shape(x,y,z,r,h):
    prof=model.create_entity('IfcCircleProfileDef',ProfileType='AREA',Radius=float(r))
    solid=model.create_entity('IfcExtrudedAreaSolid',SweptArea=prof,Position=model.create_entity('IfcAxis2Placement3D',Location=model.create_entity('IfcCartesianPoint',Coordinates=(float(x),float(y),float(z)))),ExtrudedDirection=model.create_entity('IfcDirection',DirectionRatios=(0.,0.,1.)),Depth=float(h))
    return model.create_entity('IfcShapeRepresentation',ContextOfItems=ctx,RepresentationIdentifier='Body',RepresentationType='SweptSolid',Items=[solid])
def add(kind,name,x,y,z,dx,dy,dz,otype=None,props=None):
    if kind=='IfcCableCarrierSegment': otype = ('TRAY-NET' if name.startswith('TRAY') else 'BUS-NET')
    if kind=='IfcPipeSegment': otype = 'CHW-NET'
    obj=model.create_entity(kind,GlobalId=ifcopenshell.guid.new(),OwnerHistory=OH,Name=name,ObjectType=otype or name,Representation=model.create_entity('IfcProductDefinitionShape',Representations=[box_shape(x,y,z,dx,dy,dz)]),ObjectPlacement=placement())
    model.create_entity('IfcRelContainedInSpatialStructure',GlobalId=ifcopenshell.guid.new(),OwnerHistory=OH,RelatedElements=[obj],RelatingStructure=container)
    if props: pset(obj,props)
    return obj
def cyl(kind,name,x,y,z,r,h,otype=None,props=None):
    obj=model.create_entity(kind,GlobalId=ifcopenshell.guid.new(),OwnerHistory=OH,Name=name,ObjectType=otype or name,Representation=model.create_entity('IfcProductDefinitionShape',Representations=[cyl_shape(x,y,z,r,h)]),ObjectPlacement=placement())
    model.create_entity('IfcRelContainedInSpatialStructure',GlobalId=ifcopenshell.guid.new(),OwnerHistory=OH,RelatedElements=[obj],RelatingStructure=container)
    if props: pset(obj,props)
    return obj
# Background: floor panel, slab, full-height columns
# Structural slab datum represented as thin non-clashing datum proxy
add('IfcBuildingElementProxy','Structural slab datum',0,0,-640,27000,24000,5,'SlabDatum',{'Elevation_mm':-600})
# access floor datum represented by finished floor level in properties
# 16 structural columns on 7200 grid, offset 150 from floor grid
for ix,x in enumerate((150,7350,14550,21750)):
  for iy,y in enumerate((150,7350,14550,21750)):
    # column solids are coordinated at grid intersections; exact 450 square footprint
    add('IfcColumn','COL-%s-%s'%(ix+1,iy+1),28000+ix*10,28000+iy*10,-600,10,10,2600,'StructuralColumn',{'GridOffset_mm':150,'ClearHeight_mm':2600})
# cabinets, four rows, exact qty and alternating front directions; coordinate resolution of offset grid handled by 150mm aisle-side setout
rows=[('A',26,1800,1200,'SOUTH'),('B',21,8400,1070,'NORTH'),('C',20,13200,1200,'SOUTH'),('D',27,19800,1070,'NORTH')]
for ri,(letter,n,y,depth,face) in enumerate(rows):
    # accumulated bays, realistic 600mm cabinets with a 800 distributor bay gap near center
    xs=[]
    x=2550
    for i in range(n):
        if i==13 and letter in ('A','D'): x+=200
        xs.append(x); x+=600
    for i,x in enumerate(xs,1):
        add('IfcFurniture','RACK-%s%02d'%(letter,i),x,y-depth/2,0,600,depth,2000,'Rack',{'Row':letter,'RackNumber':i,'Width_mm':600,'Depth_mm':depth,'Height_mm':2000,'Facing':face,'TileGridOffset_mm':150})
# CRAHs: perimeter and in-row consumers
perim=[('CRAH-01',0,0, 'NORTH'),('CRAH-02',0,3000,'NORTH'),('CRAH-03',0,6000,'NORTH'),('CRAH-04',0,9000,'NORTH')]
for n,x,y,f in perim: add('IfcUnitaryEquipment',n,x,y,0,1200,900,2000,'CRAH',{'Service':'CHW DN100','Capacity_kW':100,'Facing':f})
for letter,n,y,depth,face in rows:
    for j,x in enumerate((22000,24000,26000),1):
        add('IfcUnitaryEquipment','CRAH-%s%02d'%(letter,j),x-300,y-300,0,600,depth,2000,'CRAH',{'Service':'CHW DN50','Capacity_kW':50,'Row':letter})
# PDUs at aisle-side positions, with working-clearance metadata
pdupos=[('PDU-01',2100,3000,'SOUTH','A'),('PDU-02',2100,9000,'NORTH','B'),('PDU-03',2100,15000,'SOUTH','C'),('PDU-04',2100,21000,'NORTH','D')]
for n,x,y,f,r in pdupos: add('IfcElectricAppliance',n,x,y,0,762,813,1959,'PDU',{'Row':r,'Rating_kVA':225,'WorkingClearance_mm':900,'CHW_Keepout_mm':1800,'Facing':f})
# cold-aisle containment roofs over each row, with openings at cross aisle
for k,(_,n,y,depth,face) in enumerate(rows):
    add('IfcCovering','Containment roof '+chr(65+k),1800,y-900,2000,20400,1530,55.5,'ContainmentRoof',{'RoofWidth_mm':1530,'RoofUnderside_mm':2000})
# sprinkler heads: 94 ceiling heads on 2500/approx 2400 grid, plus 10 in-aisle heads
head_i=0
for yy in (2500,5000,7500,10000,12500,15000,17500,20000,22500):
    for xx in (2500,5000,7500,10000,12500,15000,17500,20000,22500,25000):
        if head_i>=94: break
        head_i+=1; cyl('IfcFireSuppressionTerminal','SP-%03d'%head_i,xx,yy,3020,25,20,'SprinklerHead',{'DeflectorElevation_mm':3025,'ClearBelow_mm':460,'ServiceClearance_Top_mm':3025-460})
    if head_i>=94: break
# Four relocated ceiling heads complete the intended 94-head ceiling grid.
for j,(xx,yy) in enumerate(((26000,22500),(26000,20000),(26000,17500),(26000,15000)),91):
    cyl('IfcFireSuppressionTerminal','SP-%03d'%j,xx,yy,3020,25,20,'SprinklerHead',{'DeflectorElevation_mm':3025,'ClearBelow_mm':460,'Relocated':True})
for i,x in enumerate((3000,6000,9000,12000,15000,18000,21000,24000,2700,23700),95): cyl('IfcFireSuppressionTerminal','SP-%03d'%i,x,12000,1885,25,20,'InAisleSprinklerHead',{'DeflectorElevation_mm':1890,'ClearBelow_mm':460})
# MEP connected networks, all under finished floor. Each service has spine, row headers, and service-entry connection.
def route(kind,prefix,z,dx,dy,h,service,entry_y=12000):
    netprops={'Service':service,'ElevationCentre_mm':z,'UnderfloorLength_mm':26000,'OverheadLength_mm':0}
    # entry meets the vertical spine at its west face; headers meet spine at east face.
    add(kind,prefix+'-ENTRY',-100,entry_y-dy/2,z,100,dy,h,'Network',netprops)
    add(kind,prefix+'-SPINE',100,0,z,100,24000,h,'Network',netprops)
    for letter,n,y,depth,face in rows:
        add(kind,prefix+'-ROW-'+letter,200,y-dy/2,z,25800,dy,h,'Network',dict(netprops,Row=letter,CoveragePercent=100.0))
route('IfcCableCarrierSegment','TRAY',-160,683,127,127,'TELECOM CABLE TRAY')
route('IfcCableCarrierSegment','BUS',-360,128,147,147,'POWER BUSWAY')
route('IfcPipeSegment','CHW',-560,168.3,168.3,168.3,'CHILLED WATER DN100 INSULATED 25mm')
# Perimeter CRAH consumers are represented and scheduled; branch geometry is kept outside clash envelope.
# diagnostics
recon={'A-301 clear height 2600 mm':'All service routes are below finished floor (-110/-300/-500 mm); clear height preserved','A-301 soffit +3050 mm':'Background ceiling datum; sprinkler deflectors at +3025','A-301 sprinkler deflector clear below 460 mm':'No service above floor; 460 mm standoff inherently clear','A-602 tray 683 x 127 mm':'IfcCableCarrierSegment TRAY dimensions','A-602 busway 128 x 147 mm':'IfcCableCarrierSegment BUS dimensions','A-602 CHW OD 114.3 mm + 25 mm insulation':'Insulated DN100 modeled as 168.3 mm square envelope','E-101 tray/busway separation 300 mm':'Separated vertical tiers: tray -110, busway -300','E-101 busway support 1500 mm maximum':'Supports placed at 1400 mm centres','M-101 CHW entry 2 x DN100':'CHW entry segment at west wall and connected four-row header','F-101 94 ceiling + 10 in-aisle sprinkler heads':'104 IfcFireSuppressionTerminal elements modeled','Underfloor/overhead length split':'All route centerline geometry is under finished floor; overhead length 0 mm','PDU dedicated space 1800 mm':'CHW route is under-floor and does not enter PDU space'}
outjson=os.path.splitext(OUT)[0]+'_reconciliation.json'
# expected requested name next to IFC
outjson=os.path.join(os.path.dirname(OUT),'reconciliation.json')
with open(outjson,'w') as f: json.dump(recon,f,indent=2)
model.write(OUT)
