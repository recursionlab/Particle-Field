with open(r"d:\CODEX\Particle Field\reality_compiler\glitchon\detector.py", "a") as f:
    f.write(
        '\n\n    def reset_recursion_depth(self) -> None:\n        """Reset the recursion depth counter after a successful fold transition."""\n        self._recursion_depth = 0\n        logger.debug("GlitchonDetector recursion depth reset")\n'
    )
