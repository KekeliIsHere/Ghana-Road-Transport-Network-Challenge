#Kekeli Yao Agblobi
#This project implements a road transport routing system for Ghana using Python.

# Key Features:
# - Reads a road network dataset from CSV or TXT files
# - Constructs a graph using an adjacency list representation
# - Implements Dijkstra’s algorithm to compute:
#       ~Shortest distance routes
#       ~Fastest travel time routes
# - Computes the top 3 shortest-distance paths between towns
# - Calculates route fuel cost and total cost
# - Recommends the best route based on total travel cost
# - Provides an interactive terminal interface
# - Supports dynamic updates to the road network (add, update, remove roads)

#Assumptions I made
#-Roads are assumed to be bidirectional, meaning travel is possible in both directions between two towns.

import csv

#Part A-Data Handling
print("Enter File name(Make sure to include extension)")
fileName=input()
roadNumber=0
towns=set()
graph={}
dataSetLoaded=False
if(fileName.lower().endswith(".csv")):
    with open(fileName,mode='r') as file:
        reader=csv.DictReader(file)
        for row in reader:            
            #Example row looks like this
            #{'source': 'Yendi', 'destination': 'Akosombo', 'distance_km': '194', 'avg_time_min': '177'}
            roadNumber+=1
            source=row["source"].strip()
            destination=row["destination"].strip()
            distance_km=int(row["distance_km"])
            avg_time_min=int(row["avg_time_min"])
            towns.add(source)
            towns.add(destination)
            #Adjacency list
            if source not in graph:
                graph[source]=[]
            graph[source].append((destination, distance_km, avg_time_min))
            if destination not in graph:
                graph[destination]=[]
            graph[destination].append((source, distance_km, avg_time_min))
        print("Total towns:", len(towns))
        print("Total directed roads:", roadNumber)
        dataSetLoaded=True      
        #Now it prints

        # for town in graph:
        #     print(f"{town}: ")
        #     for destination,distance,avg_time in graph[town]:
        #         print(f"    {destination} (Distance: {distance} km, Time: {avg_time} min)")
        
        
elif(fileName.lower().endswith(".txt")):
    with open(fileName, 'r') as file:
        for line in file:
            if line.strip() == "":
                continue
            roadNumber+=1
            separated=line.split(",")
            source=separated[0].strip()
            destination=separated[1].strip()
            distance_km=int(separated[2].strip())
            avg_time_min=int(separated[3].strip())
            towns.add(source)
            towns.add(destination)
            #Adjacency list
            if source not in graph:
                graph[source]=[]
            graph[source].append((destination, distance_km, avg_time_min))
            if destination not in graph:
                graph[destination]=[]
            graph[destination].append((source, distance_km, avg_time_min))
        print("Total towns:", len(towns))
        print("Total directed roads:", roadNumber)
        print(graph)
        dataSetLoaded=True      
else:
    print("Incorrect/Unavailable file format")
    dataSetLoaded=False      


def get_neighbors(town_name):
    if town_name in graph:
        print(f"Neighbours of {town_name}: ")
        for destination,distance,avg_time in graph[town_name]:
            print(f"    {destination} (Distance: {distance} km, Time: {avg_time} min)")
    else:
        print("Information on Town not available")

#Part B - Shortest Distance & Fastest Time.
def dijkstrasAlgo(start, end, metric,blockedTown=None):
    if start not in graph or end not in graph:
        return float('inf'), []
    # Initialize weights to infinity
    weights = {town: float('inf') for town in graph}
    previousTown = {town: None for town in graph}
    visited = set()
    weights[start] = 0

    while len(visited) < len(graph):
        # Find unvisited town with smallest weight
        current = None
        currentWeight = float('inf')
        for town in graph:
            if town not in visited and weights[town] < currentWeight:
                current = town
                currentWeight = weights[town]
        if current is None:
            break
        visited.add(current)
        # Check neighbors
        for neighbor, distance, time in graph[current]:
            if blockedTown and (current, neighbor) == blockedTown:
                continue
            if metric=="distance":
                newWeight=weights[current] + distance
            elif metric=="time":
                newWeight=weights[current] + time
            else:
                raise ValueError("Metric must be 'distance' or 'time'")
            if newWeight < weights[neighbor]:
                weights[neighbor] = newWeight
                previousTown[neighbor] = current
    # Reconstruct path
    path = []
    town = end

    while town is not None:
        path.append(town)
        town = previousTown[town]

    path.reverse()

    # Check if path exists
    if weights[end] == float('inf') or path[0] != start:
        return float('inf'), []
    else:
        return weights[end], path

    # if weights[end] == float('inf') or path[0] != start:
    #     print(f"No path exists from {start} to {end}")
    #     return float('inf'), []
    # else:
    #     if metric == "distance":
    #         print(f"{start} to {end}")
    #         print(f"Total distance: {weights[end]} km")
    #     else:
    #         print(f"Total time from {start} to {end}: {weights[end]} minutes")
    #     print("Path:", " -> ".join(path))
    #     return weights[end], path


#Part C-Top 3 Shortest Distance Paths
def topShortestPaths(start, end):
    paths = []
    blocked = None
    for i in range(3):
        dist, path = dijkstrasAlgo(start, end, "distance", blocked)
        if not path:
            break
        paths.append((dist, path))
        # block first edge of the found path
        if len(path) > 1:
            blocked = (path[0], path[1])
    print()
    print("Top 3 shortest distance paths:")

    for i, (dist, path) in enumerate(paths, start=1):
        path_names = "-".join(path)
        print(f"Path {i}")
        print("Path Names:", path_names)
        print("Total Distance:", dist, "km")
        print("Sequence of Towns:", path)
        print()

#Part D-Recommendation System(7-8)
def fuelCost(distance):
    distance_cost=(distance/8)*11.95
    return distance_cost    

def totalCost(distance,time):
    
    distance_cost=(distance/8)*11.95
    total_cost = distance_cost+ (time*0.5)
    return total_cost

def recommendedRoute(start,end):
    #This is for the shortest distance(SD)
    recommendDistance,pathDistance=dijkstrasAlgo(start,end,"distance")
    #This is for the fastest time(FT)
    recommendTime,pathTime=dijkstrasAlgo(start,end,"time")

    if not pathDistance or not pathTime:
        print("No path exists between towns.")
        return
    #Total time and distance for Shortes Distance(SD)  path
    totalDistanceSD=0
    totalTimeSD=0
    for i in range(len(pathDistance)-1):
        source=pathDistance[i]
        dst=pathDistance[i+1]
        for neighbor, distance, time in graph[source]:
            if neighbor == dst:
                totalDistanceSD += distance
                totalTimeSD += time
                break
    SDCost=totalCost(totalDistanceSD,totalTimeSD)

    #Total time and distance for Fastest Time(FT) pa
    totalDistanceFT=0
    totalTimeFT=0
    for i in range(len(pathTime)-1):
        source=pathTime[i]
        dst=pathTime[i+1]
        for neighbor, distance, time in graph[source]:
            if neighbor == dst:
                totalDistanceFT += distance
                totalTimeFT += time
                break
    FTCost=totalCost(totalDistanceFT,totalTimeFT)

    print()
    print("Distance-based path:", end=" ")
    for i in range(len(pathDistance)):
        if i == len(pathDistance)-1:
            print(pathDistance[i])
        else:
            print(pathDistance[i], end=" -> ")
    print(f"Cost: GH₵{SDCost:.2f}")

    print("Time-based path:", end=" ")
    for i in range(len(pathTime)):
        if i == len(pathTime)-1:
            print(pathTime[i])
        else:
            print(pathTime[i], end=" -> ")
    print(f"Cost: GH₵{FTCost:.2f}")
    print()
    
    if SDCost < FTCost:
        print("Recommended Route: Distance-based path (lower total cost)")
    else:
        print("Recommended Route: Time-based path (lower total cost)")

#Part E- Interactive System
def updateRoad():
    src = input("Source town: ")
    dst = input("Destination town: ")

    newDistance = int(input("New distance (km): "))
    newTime = int(input("New travel time (minutes): "))

    for i, (neighbor, distance, time) in enumerate(graph[src]):
        if neighbor == dst:
            graph[src][i] = (dst, newDistance, newTime)
            break

    for i, (neighbor, distance, time) in enumerate(graph[dst]):
        if neighbor == src:
            graph[dst][i] = (src, newDistance, newTime)
            break
    print("Road updated successfully.")

def addRoad():
    src = input("Source town: ")
    dst = input("Destination town: ")

    distance = int(input("Distance (km): "))
    time = int(input("Travel time (minutes): "))

    if src not in graph:
        graph[src] = []
    if dst not in graph:
        graph[dst] = []

    graph[src].append((dst, distance, time))
    graph[dst].append((src, distance, time))

    print("New road added.")

def removeRoad():
    src = input("Source town: ")
    dst = input("Destination town: ")

    if src in graph:
        graph[src] = [edge for edge in graph[src] if edge[0] != dst]

    if dst in graph:
        graph[dst] = [edge for edge in graph[dst] if edge[0] != src]

    print("Road removed successfully.")

   



#Final Terminal UI
while (dataSetLoaded):
    print("Ghana Road Transport Network System")
    print("1. Show neighbours of a town")
    print("2. Find shortest distance route")
    print("3. Find fastest time route")
    print("4. Show top 3 shortest paths")
    print("5. Check Fuel Cost")
    print("6. Best Route Recommendation")
    print("7. Update road")
    print("8. Add road")
    print("9. Remove road")
    print("0. Exit")

    choice = input("Enter your choice: ")
    
    if choice == "1":
        town = input("Enter town name: ")
        get_neighbors(town)

    elif choice == "2":
        start = input("Start town: ")
        end = input("Destination town: ")
        distance, path = dijkstrasAlgo(start, end, "distance")
        if distance == float('inf'):
            print("No path exists between those towns.")
        else:
            print("Shortest Distance Route")
            print("Total Distance:", distance, "km")

            print("Path:", end=" ")
            for i in range(len(path)):
                if i == len(path) - 1:
                    print(path[i])
                else:
                    print(path[i], end=" -> ")

    elif choice == "3":
        start = input("Start town: ")
        end = input("Destination town: ")

        time, path = dijkstrasAlgo(start, end, "time")
        if time == float('inf'):
            print("No path exists between those towns.")
        else:
            print("Fastest Time Route")
            print("Total Time:",time,"minutes")

            print("Path:", end=" ")
            for i in range(len(path)):
                if i == len(path) - 1:
                    print(path[i])
                else:
                    print(path[i], end=" -> ")
    elif choice=="4":
        start = input("Start town: ")
        end = input("Destination town: ")
        topShortestPaths(start, end) 
    elif choice == "5":
        start = input("Start town: ")
        end = input("Destination town: ")
        distance, path = dijkstrasAlgo(start, end, "distance")
        if not path:
            print("No path exists between those towns.")
        else:
            total_distance = 0
            for i in range(len(path)-1):
                src = path[i]
                dst = path[i+1]
                for neighbor, dist, time in graph[src]:
                    if neighbor == dst:
                        total_distance += dist
                        break
            cost = fuelCost(total_distance)
            print("Route:", end=" ")
            for i in range(len(path)):
                if i == len(path)-1:
                    print(path[i])
                else:
                    print(path[i], end=" -> ")
            print(f"Fuel Cost: GH₵{cost:.2f}")
    elif choice == "6":
        start = input("Start town: ")
        end = input("Destination town: ")
        recommendedRoute(start, end) 

    elif choice == "7":
        updateRoad()
    elif choice == "8":
        addRoad()
    elif choice == "9":
        removeRoad()
    elif choice=="0":
        print("Thank you for using the program")
        break
    else:
        print("Invalid choice. Please try again.")




       

