import json

import refrigerated_container
from port import Port
from ship import Ship
from basic_container import BasicContainer
from heavy_container import HeavyContainer
from refrigerated_container import RefrigeratedContainer
from liquid_container import LiquidContainer

def create_container(ID, weight, container_type):
    if container_type == 'R':
        return RefrigeratedContainer(ID, weight)
    if container_type == 'L':
        return LiquidContainer(ID, weight)
    if weight > 3000:
        return HeavyContainer(ID, weight)
    else:
        return BasicContainer(ID, weight)

def process_commands(commands):                   # обробка команд для ств портів, кораблів, контейнерів
    ports = {}
    ships = {}
    containers = {}

    next_container_id = 0
    next_ship_id = 0
    next_port_id = 0
    for command in commands:
        operation = command['operation']

        if operation == 1:                          # створення контейнера
            port_id = command['port']
            weight = command['weight']
            container_type = command.get('type', "")

            if port_id not in ports:
                continue

            container = create_container(next_container_id, weight, container_type)
            containers[next_container_id] = container
            ports[port_id].containers.append(container)
            next_container_id += 1

        elif operation == 2:                        # створення корабля
            port_id = command['port']

            if port_id not in ports:
                continue

            ship = Ship(next_ship_id,
                        ports[port_id],
                        command["totalWeightCapacity"],
                        command["maxNumberOfAllContainers"],
                        command["maxNumberOfHeavyContainers"],
                        command["maxNumberOfRefrigeratedContainers"],
                        command["maxNumberOfLiquidContainers"],
                        command["fuelConsumptionPerKM"]
                        )

            ships[next_ship_id] = ship
            next_ship_id += 1

        elif operation == 3:                            # створення порту
            port = Port(next_port_id, command["latitude"], command["longitude"])
            ports[next_port_id] = port
            next_port_id += 1

        elif operation == 4:                            # завантаження контейнера
            ship_id = command['ship']
            container_id = command['container']
            if ship_id in ships and container_id in containers:
                ships[ship_id].load(containers[container_id])

        elif operation == 5:                            # розвантаження контейнера
            ship_id = command['ship']
            container_id = command['container']
            if ship_id in ships and container_id in containers:
                ships[ship_id].unLoad(containers[container_id])

        elif operation == 6:                            # переміщення корабля
            ship_id = command['ship']
            port_id = command['port']

            if ship_id in ships and port_id in ports:
                ships[ship_id].sailTo(ports[port_id])

        elif operation == 7:                            # заправка корабля
            ship_id = command['ship']
            if ship_id in ships:
                ships[ship_id].reFuel(command['fuel'])

    return ports, ships

def container_ids(items, container_type):
    return sorted(
        c.ID for c in items
        if type(c) is container_type
    )

def format_containers(items):                               # групує контейнери
    groups = [("BasicContainer", BasicContainer),
              ("HeavyContainer", HeavyContainer),
              ("RefrigeratedContainer", RefrigeratedContainer),
              ("LiquidContainer", LiquidContainer)]

    lines = []
    for name, container_type in groups:
        ids = container_ids(items, container_type)
        if ids:
            lines.append(
                f" {name}: " + " ".join(map(str, ids))
            )
    return lines

def format_output(ports, ships):                            # формат виведення
    lines = []
    for port_id in sorted(ports):
        port = ports[port_id]

        lines.append(
            f" Port {port_id}: "
            f" ({port.latitude:.2f}, {port.longitude:.2f})"
        )
        lines.extend(format_containers(port.containers))
        for ship in sorted(port.current, key=lambda s: s.ID):
            lines.append(
                f" Ship {ship.ID}: {ship.fuel:.2f} "
            )
            lines.extend(format_containers(ship.containers))
    return "\n".join(lines)
def main():
    with open("input.json", "r", encoding="utf-8") as file:
        commands = json.load(file)
    ports, ships = process_commands(commands)
    result = format_output(ports, ships)

    with open("output.txt", "w", encoding="utf-8") as file:
        file.write(result)

    print(result)
if __name__ == "__main__":
        main()








