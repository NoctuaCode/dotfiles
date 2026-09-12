import QtQuick
import Quickshell.Io

Item {
  id: root

  property var bar: null
  property string moduleName: ""
  property var settings: ({})
  property string outputText: "CPU --%/--°C  RAM --%"
  property string tooltipText: "System metrics"
  readonly property bool tooltipHovered: mouse.containsMouse

  implicitWidth: label.implicitWidth + 15
  implicitHeight: bar ? bar.barSize : 26

  function refresh() {
    if (!metrics.running) metrics.running = true
  }

  function update(raw) {
    try {
      var data = JSON.parse(String(raw || "").trim())
      outputText = String(data.text || outputText)
      tooltipText = String(data.tooltip || tooltipText)
    } catch (error) {
      console.warn("system-metrics: invalid collector output: " + error)
    }
  }

  Text {
    id: label
    anchors.centerIn: parent
    text: root.outputText
    color: root.bar ? root.bar.foreground : "white"
    font.family: root.bar ? root.bar.fontFamily : "monospace"
    font.pixelSize: 12
    renderType: Text.NativeRendering
  }

  MouseArea {
    id: mouse
    anchors.fill: parent
    hoverEnabled: true
    cursorShape: Qt.PointingHandCursor

    onEntered: if (root.bar) root.bar.showTooltip(root, root.tooltipText)
    onExited: if (root.bar) root.bar.hideTooltip(root)
    onClicked: if (root.bar) root.bar.run("omarchy-launch-or-focus-tui btop")
  }

  Process {
    id: metrics
    command: ["{{HOME}}/.config/omarchy/bar/scripts/system-metrics"]
    stdout: StdioCollector {
      waitForEnd: true
      onStreamFinished: root.update(text)
    }
  }

  Timer {
    interval: 2000
    running: true
    repeat: true
    triggeredOnStart: true
    onTriggered: root.refresh()
  }
}
