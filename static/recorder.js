// 担当B：録音と試し聞き
export class VoiceRecorder {
  constructor() {
    this.audio = null;
  }

  // TODO(B): start()、stop()、play()。最大3秒で自動停止

  // 約束：声をBlobで返す。録音前は null
  getAudio() {
    return this.audio;
  }
}
