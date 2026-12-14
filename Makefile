# make run                       -> los tres algoritmos con la instancia n10
# make run INST=datos/n20.json   -> con otra instancia
# make test / make experimentos / make graficas / make todo
INST ?= datos/n10.json

run:
	python3 main.py $(INST)

test:
	python3 -m unittest -v tests.test_drones

instancias:
	python3 generar_instancias.py

experimentos:
	python3 experimentos.py

graficas:
	python3 graficas.py

todo: test experimentos graficas
