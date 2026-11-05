class Empleado:
    def __init__(self,id_empleado,nombre,salario_base,departamento):
        self.id_empleado=id_empleado
        self.nombre=nombre
        self.salario_base=salario_base
        self.departamento=departamento

    def mostrar_informacion(self):
        print(f"ID Empleado: {self.id_empleado}")
        print(f"Nombre: {self.nombre}")
        print(f"Salario base: {self.salario_base} €")
        print(f"Departamento: {self.departamento}")


class Desarrollador(Empleado):
    lenguaje_principal=""
    nivel=""

    def mostrar_informacion(self):
        print(f"ID Empleado: {self.id_empleado}")
        print(f"Nombre: {self.nombre}")
        print(f"Salario base: {self.salario_base} €")
        print(f"Departamento: {self.departamento}")
        print(f"Lenguaje principal: {self.lenguaje_principal}")
        print(f"Nivel: {self.nivel}")

class AnalistaDatos(Empleado):
    herramienta_bi=""
    especialidad=""

    def mostrar_informacion(self):
        print(f"ID Empleado: {self.id_empleado}")
        print(f"Nombre: {self.nombre}")
        print(f"Salario base: {self.salario_base} €")
        print(f"Departamento: {self.departamento}")
        print(f"Herramienta BI: {self.herramienta_bi}")
        print(f"Especialidad: {self.especialidad}")

class AdministradorSistemas(Empleado):
    sistema_operativo=""
    certificacion=""

    def mostrar_informacion(self):
            print(f"ID Empleado: {self.id_empleado}")
            print(f"Nombre: {self.nombre}")
            print(f"Salario base: {self.salario_base} €")
            print(f"Departamento: {self.departamento}")
            print(f"Sistema operativo: {self.sistema_operativo}")
            print(f"Certificacion: {self.certificacion}")

empleado1=Desarrollador(1,"Daniel Cobos",1300,"TI")
empleado1.nivel="Intermedio"
empleado1.lenguaje_principal="Java"

empleado2=Desarrollador(2,"Javier Abadia",1500,"Consultoria")
empleado2.nivel="Avanzado"
empleado2.lenguaje_principal="C++"

empleado3=AnalistaDatos(3,"Jose Álvarez",2000,"Arquitectura")
empleado3.especialidad="Lectura datos"
empleado3.herramienta_bi="Power BI"

empleado4=AnalistaDatos(4,"Mario Arribas",2200,"Ventas")
empleado4.especialidad="Ingeniería"
empleado4.herramienta_bi="Qlick View"

empleado5=AdministradorSistemas(5,"Miguel Gato",1800,"TI")
empleado5.certificacion="DP-750"
empleado5.sistema_operativo="Windows"

empleado6=AdministradorSistemas(6,"Eva Cordoba",1600,"Consultoria")
empleado6.certificacion="GH-600"
empleado6.sistema_operativo="Linux"

empleados=[empleado1,empleado2,empleado3,empleado4,empleado5,empleado6]  

for e in empleados :
    e.mostrar_informacion()
    print("-----------------------------")