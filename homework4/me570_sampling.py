"""
Contains RRT class and search test
"""
import numpy as np
from matplotlib import pyplot as plt
import me570_graph
import me570_environment


class Rrt:
    """
    A class functions that implement an improved RRT sampling-based planner.
    """
    def __init__(self, world, x_start):
        """
        Stores the arguments as internal attributes, and initializes an
        attribute graph of class Graph containing a single node at
        x_start.
        """
        self.world = world
        self.x_start = x_start
        self.graph = me570_graph.Graph([{
            'x': x_start,
            'neighbors':[],
            'neighbors_cost':[],
            'backpointer': None,
            'g': 0.0
            }])
        self.max_dist = 1.0
        self.max_dist_edge_check = 0.1
        #pass  # Substitute with your code


    def local_planner_steer(self, x_near, x_sample, max_dist):
        """
        Generate a new point x_steer by moving an incremental distance
        max_dist from x_near in the direction of x_sample. If the distance
        between x_near and x_sample is less than max_dist, then
        x_steer=x_sample.
        """
        #pass  # Substitute with your code

        # get point x_steer
        dist = np.linalg.norm(x_sample - x_near)

        # if distance to goal < max_distm then x_steer = x_sample
        if dist <= max_dist:
            return x_sample
        # otherwise: x_steer = x_near + max_dist * (x_sample-x_near)/d
        x_steer = x_near + max_dist * (x_sample - x_near)/dist
        return x_steer

    def local_planner_is_collision(self,
                                   x_edge1,
                                   x_edge2,
                                   max_dist_edge_check):
        """
        Generates nb_points equispaced points on the line between x_edge1
        and x_edge2, such that the maximum distance between two consecutive
        samples is less than max_dist_edge_check. Note that the value of
        nb_points is determined by the distance between the two points and
        max_dist_edge_check.
        """
        #pass  # Substitute with your code

        dist_x_points = np.linalg.norm(x_edge2-x_edge1)
        nb_points = max(int(np.ceil(dist_x_points / max_dist_edge_check))+1, 2)
        x_pts = np.linspace(x_edge1.flatten(), x_edge2.flatten(), nb_points).T
        flag = bool(np.any(self.world.is_collision(x_pts)))

        # step through each point and do a collision check
        return flag

    def extend(self):
        """
        The function performs the following steps:
        1 - Use SphereWorld.sample to generate a collision-free sample
            location: x_sample
        1.5-Ensure that the parameter size is large enough to
            cover the entire space.
        2 - Use graph.nearest_neighbors (with  k_neighbors=1) to find the index
            idx_near of the single closest neighbor of x_sample. Assign the
            coordinates corresponding to idx_near to x_near.
        3 - Use local_planner_steer to generate x_steer from x_near and
            x_sample.
        4 - Use local_planner_is_collision to check whether x_near can be
            connected to x_steer.
        4.5-If there is no collision, add x_steer to graph.graph_vector,
            setting its backpointer to idx_near, and updating the neighbor and
            neighbor_cost fields of self.graph.graph_vector[idx_near].
        5 - Repeat from 1 until a sample is successfully added, or
            up to 100 times.
        """
        #pass  # Substitute with your code
        # extend local planner up to 100 times
        graph_vector = self.graph.graph_vector
        for _ in range(100):
            # 1) generate collision-free example
            x_sample = self.world.sample()
            # 2) graph.nearest_neighbors to find neighbor index closest to x_sample
            if len(graph_vector) == 1:
                idx_near = 0
            else:
                idx_near = self.graph.nearest_neighbors(x_sample, 1)[0]
            x_near = graph_vector[idx_near]['x']
            # 3) use local_planner_steer to generate x_steer
            x_steer = self.local_planner_steer(x_near, x_sample, self.max_dist)
            # 4) check collisions along x_steer
            if self.local_planner_is_collision(x_near,
                                               x_steer,
                                               self.max_dist_edge_check):
                continue
            # 4.5) add x_steer with backpointer to x_near
            cost = float(np.linalg.norm(x_steer-x_near))
            idx_near = int(idx_near)          # argpartition returns np.int64
            graph_vector.append({'x': x_steer,
                                 'neighbors': [idx_near],
                                 'neighbors_cost': [cost],
                                 'backpointer': idx_near,
                                 'g': graph_vector[idx_near]['g'] + cost})
            idx_steer = len(graph_vector) - 1
            # update parent's neighbor and neighbor's cost
            graph_vector[idx_near]['neighbors'].append(idx_steer)
            graph_vector[idx_near]['neighbors_cost'].append(cost)
            return idx_steer
        # 5) return None if no sample is successful after 100 attempts
        x_steer = None
        return x_steer

    def search(self, x_start, x_end, goal_dist_threshold):
        """
        Implement a tree-based sampling search algorithm. The function performs
        the following steps:
        1 - Call extend to grow the tree with a new sample with
            location x_steer.
        2 - If the distance between   x_steer and   x_end is less then
            goal_dist_threshold, call local_planner_is_collision to try to
            connect the goal to the tree:
        2a - If the connection does  not succeed, repeat from step  1, up
            to nb_trials=1000 times.
        2b - If the connection succeeds, add   x_end to   graph (with the
            correct backpointer), and then use Graph.path to return the path
            from x_start to x_end.
        """
        #pass  # Substitute with your code

        nb_trials = 1000
        for _ in range(nb_trials):
            # 1) call extend() to grow tree with new sample at location x_steer
            idx_steer = self.extend()
            # 2) if distance x_steer -> x_end is < goal_dist_threshold
            if idx_steer is None:
                continue
            x_steer = self.graph.graph_vector[idx_steer]['x']
            if (np.linalg.norm(x_end - x_steer) < goal_dist_threshold
                and not
                self.local_planner_is_collision(x_steer,
                                                 x_end,
                                                 self.max_dist_edge_check)):
                graph_vector = self.graph.graph_vector
                cost = float(np.linalg.norm(x_end - x_steer))
                idx_steer = int(idx_steer)
                graph_vector.append({'x': x_end,
                                     'neighbors': [idx_steer],
                                     'neighbors_cost': [cost],
                                     'backpointer': idx_steer,
                                     'g': graph_vector[idx_steer]['g'] + cost})
                idx_goal = len(graph_vector) - 1
                graph_vector[idx_steer]['neighbors'].append(idx_goal)
                graph_vector[idx_steer]['neighbors_cost'].append(cost)
                return self.graph.path(0, idx_goal)

                # call local_planner_is_collision() to connect goal to the tree

                # if connection does not succeed, repeat up to nb_trials = 1000

                # If connection succeeds, add x_end to grah with backpointer

                #each column is coordinates from x_start to x_end.

        return np.zeros((2,0))

def rrt_search_test():
    """
    
    1 - Loads the variables world, x_start and x_end from the file
    sphereWorld.mat.
    2 - For each starting location (column) in x_start, and each goal
    location (column) in x_goal, calls Rrt.search to find a path.
    3 - Calls Sphereworld.plot and then overimposes all the trajectories from
    the start locations to the goal location.
    """
    #pass  # Substitute with your code
    plt.clf()
    world = me570_environment.SphereWorld()
    path = []
    goal_dist_threshold = 0.5

    for i_s in range(world.x_start.shape[1]):
        for i_g in range(world.x_goal.shape[1]):
            x_s, x_g = world.x_start[:, [i_s]], world.x_goal[:, [i_g]]
            path.append(Rrt(world, x_s).search(x_s, x_g, goal_dist_threshold))
    world.plot()
    for x_path in path:
        plt.plot(x_path[0, :], x_path[1, :])
    plt.title("RRT Implementation, Circular Obstacles, goal_threshold = 0.5")
    plt.show()

