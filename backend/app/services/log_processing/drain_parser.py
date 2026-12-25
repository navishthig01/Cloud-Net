
from drain3 import TemplateMiner
from drain3.template_miner_config import TemplateMinerConfig


class DrainLogParser:
    """Parses log messages and identifies common log patterns."""

    def __init__(self):
        config = TemplateMinerConfig()

        # Configure Drain3
        config.drain_sim_th = 0.4
        config.drain_depth = 4
        config.drain_max_children = 100

        # Create the Drain3 parser
        self.template_miner = TemplateMiner(config=config)

    def parse_message(self, message: str) -> dict:
        """Convert a raw log message into a log template."""

        result = self.template_miner.add_log_message(message)

        return {
            "event_id": result["cluster_id"],
            "template": result["template_mined"],
            "change_type": str(result["change_type"]),
            "cluster_size": result["cluster_size"]
        }
