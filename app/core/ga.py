"""
Genetic Algorithm implementation for TSP routing.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple


@dataclass
class GAConfig:
    population_size: int = 60
    generations: int = 200
    mutation_rate: float = 0.12
    selection_method: str = "tournament"  # tournament, roulette, rank, elitism
    crossover_method: str = "order_crossover_OX"  # order_crossover_OX, pmx, one_point, two_point
    mutation_method: str = "swap"  # swap, inversion
    elitism_rate: float = 0.1
    tournament_size: int = 4
    seed: Optional[int] = 42


class Individual:
    def __init__(self, genes: List[int]):
        self.genes = genes
        self.fitness: Optional[float] = None

    def copy(self) -> "Individual":
        clone = Individual(self.genes.copy())
        clone.fitness = self.fitness
        return clone


class GeneticAlgorithm:
    def __init__(self, config: GAConfig, fitness_func: Callable[[List[int]], float]):
        self.config = config
        self.fitness_func = fitness_func
        self.population: List[Individual] = []
        self.history_best: List[float] = []

        if self.config.seed is not None:
            random.seed(self.config.seed)

    def initialize_population(self, num_nodes: int):
        self.population = []
        base = list(range(num_nodes))
        for _ in range(self.config.population_size):
            genes = base.copy()
            random.shuffle(genes)
            ind = Individual(genes)
            ind.fitness = self.fitness_func(ind.genes)
            self.population.append(ind)

    def evaluate(self):
        for ind in self.population:
            if ind.fitness is None:
                ind.fitness = self.fitness_func(ind.genes)

    def select_parent(self) -> Individual:
        method = self.config.selection_method
        if method == "tournament":
            k = max(2, self.config.tournament_size)
            contenders = random.sample(self.population, k)
            return min(contenders, key=lambda i: i.fitness).copy()
        if method == "roulette":
            epsilon = 1e-9
            weights = [1.0 / (ind.fitness + epsilon) for ind in self.population]
            return random.choices(self.population, weights=weights, k=1)[0].copy()
        if method == "rank":
            ranked = sorted(self.population, key=lambda i: i.fitness)
            weights = list(range(1, len(ranked) + 1))
            return random.choices(ranked, weights=weights, k=1)[0].copy()
        if method == "elitism":
            elite_count = int(self.config.elitism_rate * len(self.population))
            elite_count = min(max(1, elite_count), len(self.population))
            ranked = sorted(self.population, key=lambda i: i.fitness)
            return random.choice(ranked[:elite_count]).copy()
        return random.choice(self.population).copy()

    def crossover(self, p1: Individual, p2: Individual) -> Tuple[Individual, Individual]:
        method = self.config.crossover_method
        if method == "pmx":
            return self.crossover_pmx(p1, p2)
        if method == "one_point":
            return self.crossover_one_point(p1, p2)
        if method == "two_point":
            return self.crossover_two_point(p1, p2)
        return self.crossover_ox(p1, p2)

    def crossover_ox(self, p1: Individual, p2: Individual) -> Tuple[Individual, Individual]:
        size = len(p1.genes)
        a, b = sorted(random.sample(range(size), 2))
        child1 = [-1] * size
        child2 = [-1] * size

        child1[a:b] = p1.genes[a:b]
        child2[a:b] = p2.genes[a:b]

        def fill(child, parent):
            idx = b
            for gene in parent:
                if gene in child:
                    continue
                if idx >= size:
                    idx = 0
                while child[idx] != -1:
                    idx += 1
                    if idx >= size:
                        idx = 0
                child[idx] = gene
            return child

        child1 = fill(child1, p2.genes)
        child2 = fill(child2, p1.genes)
        return Individual(child1), Individual(child2)

    def crossover_pmx(self, p1: Individual, p2: Individual) -> Tuple[Individual, Individual]:
        size = len(p1.genes)
        a, b = sorted(random.sample(range(size), 2))
        child1 = p1.genes.copy()
        child2 = p2.genes.copy()

        def pmx(child, parent):
            for i in range(a, b):
                if parent[i] not in child[a:b]:
                    value = parent[i]
                    pos = i
                    while True:
                        value2 = child[pos]
                        pos = parent.index(value2)
                        if pos < a or pos >= b:
                            break
                    child[pos] = value
            for i in range(a, b):
                child[i] = parent[i]
            return child

        child1 = pmx(child1, p2.genes)
        child2 = pmx(child2, p1.genes)
        return Individual(child1), Individual(child2)

    def crossover_one_point(self, p1: Individual, p2: Individual) -> Tuple[Individual, Individual]:
        size = len(p1.genes)
        cut = random.randint(1, size - 2)

        def build(prefix, other):
            child = prefix + [g for g in other if g not in prefix]
            return child

        child1 = build(p1.genes[:cut], p2.genes)
        child2 = build(p2.genes[:cut], p1.genes)
        return Individual(child1), Individual(child2)

    def crossover_two_point(self, p1: Individual, p2: Individual) -> Tuple[Individual, Individual]:
        return self.crossover_ox(p1, p2)

    def mutate(self, ind: Individual) -> Individual:
        if random.random() > self.config.mutation_rate:
            return ind
        genes = ind.genes.copy()
        if self.config.mutation_method == "inversion":
            i, j = sorted(random.sample(range(len(genes)), 2))
            genes[i:j] = reversed(genes[i:j])
        else:
            i, j = random.sample(range(len(genes)), 2)
            genes[i], genes[j] = genes[j], genes[i]
        ind.genes = genes
        ind.fitness = None
        return ind

    def evolve_generation(self) -> Individual:
        self.evaluate()
        ranked = sorted(self.population, key=lambda i: i.fitness)
        elite_count = int(self.config.elitism_rate * len(self.population))
        elite_count = min(max(0, elite_count), max(0, len(self.population) - 1))
        elites = [ind.copy() for ind in ranked[:elite_count]]

        new_population = elites
        while len(new_population) < self.config.population_size:
            p1 = self.select_parent()
            p2 = self.select_parent()
            c1, c2 = self.crossover(p1, p2)
            new_population.extend([self.mutate(c1), self.mutate(c2)])

        self.population = new_population[: self.config.population_size]
        self.evaluate()
        best = min(self.population, key=lambda i: i.fitness)
        self.history_best.append(best.fitness)
        return best.copy()

    def run(
        self,
        num_nodes: int,
        on_generation: Optional[Callable[[int, Individual, List[float]], None]] = None,
        stop_flag: Optional[Callable[[], bool]] = None,
    ) -> Individual:
        self.initialize_population(num_nodes)
        best = min(self.population, key=lambda i: i.fitness)
        self.history_best = [best.fitness]

        for gen in range(1, self.config.generations + 1):
            if stop_flag and stop_flag():
                break
            best = self.evolve_generation()
            if on_generation:
                on_generation(gen, best.copy(), self.history_best.copy())
        return best.copy()
