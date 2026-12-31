import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

//! Application entry point for the Casio F-91W Garmin Forerunner 570 watch face.
class CasioF91WApp extends Application.AppBase {
    private var _view as CasioF91WView?;

    public function initialize() {
        AppBase.initialize();
    }

    public function onStart(state as Dictionary?) as Void {
    }

    public function onStop(state as Dictionary?) as Void {
    }

    public function getInitialView() as [Views] or [Views, InputDelegates] {
        _view = new CasioF91WView();
        return [_view];
    }

    public function onSettingsChanged() as Void {
        if (_view != null) {
            _view.onSettingsChanged();
        } else {
            WatchUi.requestUpdate();
        }
    }
}
