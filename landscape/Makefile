.PHONY: all
all: engine.so routing.so sheet.so

engine.so: engine.cpp
	$(CXX) -std=c++17 -O3 -Wall -Wextra -ffp-contract=off -fPIC -shared $< -o $@

routing.so: routing.cpp
	$(CXX) -std=c++17 -O3 -Wall -Wextra -ffp-contract=off -fPIC -shared $< -o $@

sheet.so: sheet.cpp
	$(CXX) -std=c++17 -O3 -Wall -Wextra -ffp-contract=off -fPIC -shared $< -o $@
