import * as Phaser from "phaser";

class Check extends Phaser.Scene {
	create(): void {
		this.add.rectangle(160, 90, 80, 40, 0x3366cc);
		document.body.dataset.scene = "ready";
	}
}

new Phaser.Game({
	type: Phaser.AUTO,
	width: 320,
	height: 180,
	parent: "game",
	scene: Check,
});
