"""Base de conocimiento para una red bayesiana de diagnostico INICIAL.
Los valores son hipoteticos para prueba academica; NO proceden de campo.
"""
from collections import OrderedDict
SEED = 2026
CAUSES = OrderedDict([
 ('C1',('Malware o virus', 'Software', 0.12)),
 ('C2',('Falta o falla de memoria RAM', 'Hardware', 0.10)),
 ('C3',('Disco duro o SSD defectuoso', 'Hardware', 0.10)),
 ('C4',('Sobrecalentamiento', 'Energia y temperatura', 0.11)),
 ('C5',('Falla de fuente de poder', 'Energia y temperatura', 0.08)),
 ('C6',('Problema de bateria o cargador', 'Energia y temperatura', 0.08)),
 ('C7',('Error del sistema operativo', 'Software', 0.13)),
 ('C8',('Driver incompatible o danado', 'Software', 0.10)),
 ('C9',('Problema de red', 'Red', 0.10)),
 ('C10',('Exceso de programas en segundo plano', 'Software', 0.08)),
])
SYMPTOMS = OrderedDict([
 ('S1','El equipo funciona muy lento'),
 ('S2','El equipo se apaga repentinamente'),
 ('S3','La temperatura del equipo es elevada'),
 ('S4','Aparece una pantalla azul'),
 ('S5','El equipo se reinicia sin aviso'),
 ('S6','El equipo no enciende'),
 ('S7','No hay conexion a internet'),
 ('S8','Se oye un ruido inusual en el disco'),
 ('S9','Los programas se cierran solos'),
 ('S10','Aparece un error al iniciar el sistema'),
 ('S11','El ventilador hace demasiado ruido'),
 ('S12','Hay archivos danados o inaccesibles'),
 ('S13','El teclado o el raton no responde'),
 ('S14','La bateria no carga'),
 ('S15','Aparecen alertas de virus o publicidad invasiva'),
 ('S16','Hay muchos programas activos en segundo plano'),
 ('S17','El adaptador de red no se reconoce o esta deshabilitado'),
])
# Se parte de la matriz del informe de Unidad I. S16 y S17 son ampliaciones
# DOCUMENTADAS: extraidas de escenarios del mismo informe para desambiguar.
REL = {
 'C1': {'S1':.78,'S9':.71,'S12':.37,'S15':.94},
 'C2': {'S1':.77,'S4':.83,'S5':.70,'S9':.67},
 'C3': {'S1':.69,'S8':.94,'S10':.74,'S12':.85},
 'C4': {'S2':.88,'S3':.95,'S11':.91},
 'C5': {'S2':.85,'S5':.66,'S6':.89},
 'C6': {'S2':.48,'S6':.86,'S14':.97},
 'C7': {'S4':.74,'S9':.77,'S10':.88,'S5':.36},
 'C8': {'S4':.69,'S7':.61,'S13':.82,'S17':.70},
 'C9': {'S7':.97,'S17':.31},
 'C10': {'S1':.92,'S16':.96,'S9':.28},
}
# Base no observada: presencia incidental del sintoma para otra causa.
BACKGROUND = {'S1':.18,'S2':.05,'S3':.05,'S4':.07,'S5':.07,'S6':.05,
 'S7':.08,'S8':.02,'S9':.12,'S10':.06,'S11':.07,'S12':.04,
 'S13':.04,'S14':.03,'S15':.03,'S16':.12,'S17':.04}
RECOMMENDATIONS = {
'C1':['Ejecutar un analisis con antivirus actualizado.','Revisar extensiones y programas recientemente instalados.'],
'C2':['Revisar uso de memoria y probar diagnostico de RAM.','Si persisten bloqueos, acudir a soporte tecnico.'],
'C3':['Respaldar archivos de inmediato si el equipo aun permite acceder.','Revisar el estado SMART y evitar operaciones de escritura innecesarias.'],
'C4':['Apagar el equipo si se sobrecalienta de forma reiterada.','Revisar ventilacion y consultar mantenimiento tecnico para limpieza.'],
'C5':['Desconectar el equipo si presenta olor a quemado o chispas.','Solicitar revision de la fuente a un tecnico; no abrirla.'],
'C6':['Verificar el cargador compatible y las conexiones externas.','Solicitar revision de bateria si se hincha o se sobrecalienta.'],
'C7':['Revisar mensajes del sistema y actualizaciones recientes.','Realizar copia de seguridad antes de cualquier reparacion.'],
'C8':['Verificar dispositivos con error en el administrador de dispositivos.','Actualizar o reinstalar drivers solo desde el fabricante.'],
'C9':['Reiniciar el router cuando sea seguro y comprobar otros dispositivos.','Revisar configuracion IP o contactar al proveedor.'],
'C10':['Revisar aplicaciones de inicio y consumo de CPU/RAM.','Cerrar aplicaciones innecesarias sin desactivar procesos del sistema.'],
}
