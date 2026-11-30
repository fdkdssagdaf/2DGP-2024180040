import unittest

from shadow_boundary_demo import (
    GRAVITY,
    GROUND_Y,
    JUMP_SPEED,
    STAGES,
    ShadowBoundaryDemo,
)


class StageProgressionTests(unittest.TestCase):
    def make_game(self):
        game = object.__new__(ShadowBoundaryDemo)
        game.keys = set()
        game.won = False
        game.finished = False
        game.load_stage(0)
        return game

    def test_all_three_stages_have_distinct_puzzle_layouts(self):
        self.assertEqual(len(STAGES), 3)
        self.assertEqual(len({stage["box_x"] for stage in STAGES}), 3)
        self.assertEqual(len({stage["switch_x"] for stage in STAGES}), 3)

    def test_switch_requires_box_on_plate_and_ground(self):
        game = self.make_game()
        game.box_x = game.stage["switch_x"]
        game.box_y = GROUND_Y + 18
        self.assertTrue(game.switch_on)

        game.box_y += 20
        self.assertFalse(game.switch_on)

    def test_exit_requires_switch_and_the_configured_world(self):
        game = self.make_game()
        game.player.x = game.stage["door_x"] + 1
        game.player.y = game.stage["door_y"]
        game.update(0)
        self.assertFalse(game.won)

        game.box_x = game.stage["switch_x"]
        game.box_y = GROUND_Y + 18
        game.update(0)
        self.assertFalse(game.won)

        game.world_index = 1
        game.update(0)
        self.assertTrue(game.won)

    def test_upper_door_route_requires_switching_worlds(self):
        routes = (
            (("현실", 125), ("그림자", 190), ("현실", 255), ("그림자", 320), ("그림자", 370)),
            (("그림자", 130), ("현실", 195), ("그림자", 260), ("현실", 325), ("현실", 375)),
            (("현실", 130), ("그림자", 195), ("현실", 260), ("그림자", 325), ("그림자", 375)),
        )
        max_jump_height = JUMP_SPEED**2 / (2 * GRAVITY)

        for stage, route in zip(STAGES, routes):
            self.assertGreater(stage["door_y"], GROUND_Y + 250)
            self.assertIn(stage["exit_world"], [world for world, _ in route])
            self.assertGreater(len({world for world, _ in route}), 1)

            previous_top = GROUND_Y
            previous_platform = (0, 800)
            for world, top in route:
                platform = next(
                    platform
                    for platform in stage["platforms"][world]
                    if platform[2] == top
                )
                self.assertLessEqual(top - previous_top, max_jump_height)
                self.assertGreater(platform[1], previous_platform[0])
                self.assertGreater(previous_platform[1], platform[0])
                previous_top = top
                previous_platform = platform[:2]

            for world in ("현실", "그림자"):
                reachable_tops = {GROUND_Y}
                changed = True
                while changed:
                    changed = False
                    for _, _, top in stage["platforms"][world]:
                        if any(
                            0 < top - reached <= max_jump_height
                            for reached in reachable_tops
                        ) and top not in reachable_tops:
                            reachable_tops.add(top)
                            changed = True
                self.assertNotIn(stage["door_y"], reachable_tops)

    def test_restart_keeps_current_stage(self):
        game = self.make_game()
        game.load_stage(1)
        game.won = True
        game.restart_stage()

        self.assertEqual(game.stage_index, 1)
        self.assertFalse(game.won)

    def test_advancing_after_final_stage_marks_game_complete(self):
        game = self.make_game()
        game.load_stage(len(STAGES) - 1)

        game.advance_stage()

        self.assertTrue(game.finished)
        self.assertTrue(game.won)
