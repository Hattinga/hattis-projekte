def corners(n):
    for sx in [-1,1]:
        for sy in [-1,1]:
            def point(u,v):
                return (121+sx*u,sy*v)
            def solid(key,poly,top):
                mesh=groups[n][1][key]
                uv=mesh.loops.layers.uv.verify()
                layers=[[mesh.verts.new((x,y,z)) for x,y in poly] for z in [1.22,top]]
                low,high=layers
                faces=[mesh.faces.new(low[::-1]),mesh.faces.new(high)]
                for j in range(len(poly)):
                    faces.append(mesh.faces.new([low[j-1],low[j],high[j],high[j-1]]))
                bmesh.ops.recalc_face_normals(mesh,faces=faces)
                for f in faces:
                    for loop in f.loops:
                        x,y,z=loop.vert.co
                        loop[uv].uv=(x+.1*z,y+.2*z)
            def arc(r):
                return [point(10-r*math.cos(j*math.pi/32),10-r*math.sin(j*math.pi/32)) for j in range(17)]
            road=arc(5)
            solid('Asphalt',[point(5,5)]+road,1.4)
            solid('Concrete',road+arc(3.5)[::-1],1.52)

