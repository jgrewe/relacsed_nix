import json
import logging
import pathlib

from enum import Enum, auto

from .buffers import Singleton

log = logging.getLogger(__name__)


class Configuration(Enum):
    """Flags to control the configurations.
    """
    Default = auto()  # Choose the default configurations part of the utils package
    Local = auto()  # Choose the local configurations, if present.
    Automatic = auto()  # Automatically choose: Local configs override default configs


class Config(metaclass=Singleton):
    """ """

    trace_configuration_name = "trace_configs"
    log_level_name = "log_level"

    def __init__(self) -> None:
        super().__init__()
        log.debug("Init Config!")
        self._default_config = {}
        self._local_config = {}
        self._read_default_config()
        self._read_local_config()

    def _read_default_config(self):
        log.debug("Config: default configurations")
        here = pathlib.Path(__file__)
        config_file = here.parent / "default_config.json"

        if not config_file.exists():
            print("Dflt config does not exist!")
            log.warning("rlxnix.Config: no default configuration found (%s)!", config_file)
            return

        with open(config_file, encoding="utf-8") as f:
            infodict = json.load(f)
        self._default_config = infodict

    def _read_local_config(self):
        log.debug("Config: Read local configurations!")
        local = pathlib.Path.cwd()
        config_file = local / "config.json"
        if config_file.exists():
            with open(config_file, encoding="utf-8") as f:
                local_config = json.load(f)
            self._local_config = local_config
        else:
            log.info("rlxnix.Config: no local configuration found (%s)!", config_file)

    def _get_trace_config(self, config_dict, plugin, signal=None):
        if self.trace_configuration_name in config_dict.keys():
            c_dict = config_dict[self.trace_configuration_name]
            if plugin in c_dict:
                log.debug("Config found key %s in config {plugin in c_dict}!", plugin)
                cfg = c_dict.get(plugin, None)
                if cfg is not None:
                    if signal is not None:
                        if signal in cfg.keys():
                            return cfg[signal]
                        else:
                            return None
                    else:
                        return cfg
        return None

    def trace_configuration(self, plugin, signal=None):
        """[summary]

        Parameters
        ----------
        plugin : [type]
            [description]
        signal : [type], optional
            [description], by default None

        Returns
        -------
        [type]
            [description]
        """
        cfg = self._get_trace_config(self._local_config, plugin, signal)
        if cfg is not None:
            return cfg
        return self._get_trace_config(self._default_config, plugin, signal)

    def _get_log_level(self, configuration):
        if self.log_level_name in configuration:
            return configuration[self.log_level_name]
        else:
            return None

    @property
    def has_local_config(self):
        return len(self._local_config) > 0

    def log_level(self, config_type=Configuration.Automatic):
        ll = None
        if config_type == Configuration.Local or config_type == Configuration.Automatic:
            ll = self._get_log_level(self._local_config)
        if ll is None and (
            config_type == Configuration.Automatic
            or config_type == Configuration.Default
        ):
            ll = self._get_log_level(self._default_config)
        return ll
