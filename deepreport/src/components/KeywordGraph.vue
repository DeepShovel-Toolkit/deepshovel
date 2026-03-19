<template>
  <div>
    <div id="mountNode"></div>
  </div>
</template>
<script>
import G6 from "@antv/g6";
import agree from "@/assets/agree.svg";
import disagree from "@/assets/disagree.svg";
import agree_fill from "@/assets/agree_fill.svg";
import disagree_fill from "@/assets/disagree_fill.svg";
export default {
  data() {
    return {
      graph: {},
      filterData: {
        maxWidth: 540,
        fontSize: 10,
      },
      agree,
      disagree,
      agree_fill,
      disagree_fill,
      currentNodeShape: null,
    };
  },
  props: {
    currentTargetKnowledge: {
      type: String,
      default: "",
    },
    currentSourceKnowledge: {
      type: String,
      default: "",
    },
    currentTargetName: {
      type: String,
      default: "",
    },
    currentSourceName: {
      type: String,
      default: "",
    },
    knowledge_text: {
      type: String,
      default: "",
    },
    isAgree: {
      type: Number,
      default: -1,
    },
  },
  watch: {
    currentSourceKnowledge(nv) {
      const model = {
        id: "child-a",
        label: this.fittingString(
          this.currentSourceName,
          this.filterData.maxWidth,
          this.filterData.fontSize
        ),
        children: [
          {
            id: "child-a-1",
            label: this.fittingString(
              nv,
              this.filterData.maxWidth - 290,
              this.filterData.fontSize
            ),
          },
        ],
      };
      // 通过ID查询节点实例
      const item = this.graph.findById("child-a");
      this.graph.updateItem(item, model);
      const itemChild = this.graph.findById("child-a-1");
      this.graph.updateItem(itemChild, {
        id: "child-a-1",
        label: this.fittingString(
          nv,
          this.filterData.maxWidth - 290,
          this.filterData.fontSize
        ),
      });
    },
    currentTargetKnowledge(nv) {
      const model = {
        id: "child-b",
        label: this.fittingString(
          this.currentTargetName,
          this.filterData.maxWidth,
          this.filterData.fontSize
        ),
        children: [
          {
            id: "child-b-1",
            label: this.fittingString(
              nv,
              this.filterData.maxWidth - 290,
              this.filterData.fontSize
            ),
          },
        ],
      };
      // 通过ID查询节点实例
      const item = this.graph.findById("child-b");
      this.graph.updateItem(item, model);
      const itemChild = this.graph.findById("child-b-1");
      this.graph.updateItem(itemChild, {
        id: "child-b-1",
        label: this.fittingString(
          nv,
          this.filterData.maxWidth - 290,
          this.filterData.fontSize
        ),
      });
    },
    knowledge_text(nv) {
      console.log(
        "knowledge_text",
        this.currentSourceName,
        this.currentSourceKnowledge
      );
      const model = {
        id: "root",
        // label: "demonstrated",
        label: this.fittingString(
          nv,
          this.filterData.maxWidth,
          this.filterData.fontSize
        ),
        children: [
          {
            id: "child-a",
            label: this.fittingString(
              this.currentSourceName,
              this.filterData.maxWidth,
              this.filterData.fontSize
            ),
            children: [
              {
                id: "child-a-1",
                label: this.fittingString(
                  this.currentSourceKnowledge,
                  this.filterData.maxWidth,
                  this.filterData.fontSize
                ),
              },
            ],
          },
          {
            id: "child-b",
            label: this.fittingString(
              this.currentTargetName,
              this.filterData.maxWidth,
              this.filterData.fontSize
            ),
            children: [
              {
                id: "child-b-1",
                label: this.fittingString(
                  this.currentTargetKnowledge,
                  this.filterData.maxWidth,
                  this.filterData.fontSize
                ),
              },
            ],
          },
        ],
      };
      const item = this.graph.findById("root");
      this.graph.updateItem(item, model);
      // 更改a
      const modela = {
        id: "child-a",
        label: this.fittingString(
          this.currentSourceName,
          this.filterData.maxWidth,
          this.filterData.fontSize
        ),
        children: [
          {
            id: "child-a-1",
            label: this.fittingString(
              this.currentSourceKnowledge,
              this.filterData.maxWidth,
              this.filterData.fontSize
            ),
          },
        ],
      };
      // 更改b
      const modelb = {
        id: "child-b",
        label: this.fittingString(
          this.currentTargetName,
          this.filterData.maxWidth,
          this.filterData.fontSize
        ),
        children: [
          {
            id: "child-b-1",
            label: this.fittingString(
              this.currentTargetKnowledge,
              this.filterData.maxWidth,
              this.filterData.fontSize
            ),
          },
        ],
      };
      // 通过ID查询节点实例
      const itema = this.graph.findById("child-a");
      this.graph.updateItem(itema, modela);
      const itemb = this.graph.findById("child-b");
      this.graph.updateItem(itemb, modelb);
    },
    isAgree(nv) {
      const rootNode = this.graph.findById("root");
      if (rootNode) {
        const shapeList = rootNode.get("group").cfg.children;
        const agree = shapeList[shapeList.length - 2];
        const disagree = shapeList[shapeList.length - 1];
        agree.attr("img", nv === 1 ? this.agree_fill : this.agree);
        disagree.attr("img", nv === 0 ? this.disagree_fill : this.disagree);
      }
    },
  },
  mounted() {
    this.initGraph();
  },
  methods: {
    initGraph() {
      const EXPAND_ICON = function EXPAND_ICON(x, y, r) {
        return [
          ["M", x - r, y],
          ["a", r, r, 0, 1, 0, r * 2, 0],
          ["a", r, r, 0, 1, 0, -r * 2, 0],
          ["M", x - r + 4, y],
          ["L", x - r + 2 * r - 4, y],
          ["M", x - r + r, y - r + 4],
          ["L", x, y + r - 4],
        ];
      };
      // root node
      G6.registerNode("root", {
        draw: (cfg, group) => {
          const size = [340, 210];
          const keyShape = group.addShape("rect", {
            attrs: {
              width: size[0],
              height: size[1],
              x: -size[0] / 2,
              y: -size[1] / 2,
              fill: "rgb(19, 33, 92)",
              radius: 5,
            },
            draggable: true,
            name: "root-keyshape",
          });
          group.addShape("text", {
            attrs: {
              width: size[0],
              text: cfg.label,
              fill: "rgba(255, 255, 255, 0.85)",
              fontSize: 6,
              x: 10 - size[0] / 2,
              y: 0,
              textAlign: "left",
              textBaseline: "middle",
            },
            draggable: true,
            name: "ratio-shape",
          });
          group.addShape("circle", {
            attrs: {
              x: -size[0] / 2 - 7,
              y: 0,
              r: 13,
              fill: "rgba(47, 84, 235, 0.05)",
              opacity: 0,
              zIndex: 2,
            },
            // must be assigned in G6 3.3 and later versions. it can be any string you want, but should be unique in a custom item type
            name: "collapse-icon-bg",
          });
          group.addShape("marker", {
            attrs: {
              x: -size[0] / 2 - 7,
              y: 0,
              r: 7,
              // symbol: collapsed ? EXPAND_ICON : COLLAPSE_ICON,
              symbol: EXPAND_ICON,
              stroke: "rgba(0,0,0,0.25)",
              fill: "rgba(0,0,0,0)",
              lineWidth: 1,
              cursor: "pointer",
            },
            // must be assigned in G6 3.3 and later versions. it can be any string you want, but should be unique in a custom item type
            name: "collapse-icon",
          });
          // group.addShape("image", {
          //   attrs: {
          //     x: size[0] / 2,
          //     y: -20,
          //     width: 16,
          //     height: 16,
          //     img: this.isAgree === 1 ? this.agree_fill : this.agree,
          //     cursor: "pointer",
          //   },
          //   // must be assigned in G6 3.3 and later versions. it can be any string you want, but should be unique in a custom item type
          //   name: "agree-image-shape",
          // });
          // group.addShape("image", {
          //   attrs: {
          //     x: size[0] / 2,
          //     y: 4,
          //     width: 16,
          //     height: 16,
          //     img: this.isAgree === 0 ? this.disagree_fill : this.disagree,
          //     cursor: "pointer",
          //   },
          //   // must be assigned in G6 3.3 and later versions. it can be any string you want, but should be unique in a custom item type
          //   name: "disagree-image-shape",
          // });

          return keyShape;
        },
      });

      // level1 node
      G6.registerNode(
        "level1node",
        {
          draw: (cfg, group) => {
            const size = [100, 20];
            const keyShape = group.addShape("rect", {
              attrs: {
                width: size[0],
                height: size[1],
                x: -size[0] / 1,
                y: -size[1] / 2,
                fill: "rgb(213, 225, 247)",
                radius: 5,
              },
              draggable: true,
              name: "level1node-keyshape",
            });
            group.addShape("text", {
              attrs: {
                text: cfg.label,
                fill: "rgba(19, 33, 92, 0.65)",
                fontSize: 6,
                x: -size[0] / 2,
                y: 0,
                textAlign: "center",
                textBaseline: "middle",
              },
              draggable: true,
              name: "label-shape",
            });
            return keyShape;
          },
          update: undefined,
        },
        "rect"
      );

      // other node
      G6.registerNode(
        "othernode",
        {
          draw: (cfg, group) => {
            const size = [140, 100];
            const keyShape = group.addShape("rect", {
              attrs: {
                width: size[0],
                height: size[1],
                x: -size[0] / 2,
                y: -size[1] / 2,
                fill: "rgb(213, 225, 247)",
                radius: 5,
              },
              draggable: true,
              name: "level1node-keyshape",
            });
            group.addShape("text", {
              attrs: {
                // text: fittingString(`${cfg.label}`, 200, 6),
                text: cfg.label,
                fill: "rgba(19, 33, 92, 0.65)",
                fontSize: 5,
                x: 10 - size[0] / 2,
                y: 0,
                textAlign: "left",
                textBaseline: "middle",
              },
              draggable: true,
              name: "label-shape",
            });
            // group.addShape("text", {
            //   attrs: {
            //     text: `${cfg.subLabel}`,
            //     fill: "rgba(19, 33, 92, 0.65)",
            //     fontSize: 8,
            //     fontWeight: 800,
            //     x: 10 - size[0] / 2,
            //     y: 8,
            //     textAlign: "left",
            //   },
            //   draggable: true,
            //   name: "sublabel-shape",
            // });
            // group.addShape("rect", {
            //   attrs: {
            //     x: 12,
            //     y: -4,
            //     width: 25,
            //     height: 8,
            //     radius: 4,
            //     fill: cfg.increase
            //       ? "rgb(127, 193, 193)"
            //       : "rgb(220, 124, 125)",
            //   },
            //   draggable: true,
            //   name: "ratio-box",
            // });
            // group.addShape("text", {
            //   attrs: {
            //     text: `${cfg.ratio}%`,
            //     fill: "rgba(255, 255, 255, 0.85)",
            //     fontSize: 6,
            //     x: 18,
            //     y: -3,
            //     textAlign: "left",
            //     textBaseline: "top",
            //   },
            //   draggable: true,
            //   name: "ratio-shape",
            // });
            // if (cfg.operator) {
            //   group.addShape("rect", {
            //     attrs: {
            //       x: -8,
            //       y: 27,
            //       width: 16,
            //       height: 16,
            //       lineWidth: 1,
            //       stroke: "#aaa",
            //       lineDash: [2, 1],
            //       opacity: 0,
            //     },
            //     name: "operator-box",
            //   });
            //   group.addShape("circle", {
            //     attrs: {
            //       r: 6,
            //       x: 0,
            //       y: 35,
            //       fill: "rgba(240, 90, 109, 0.15)",
            //     },
            //     name: "operator-circle",
            //   });
            //   group.addShape("text", {
            //     attrs: {
            //       text: cfg.operator,
            //       x: 0,
            //       y: 34,
            //       fontSize: 12,
            //       fill: "rgba(240, 90, 109, 0.85)",
            //       textAlign: "center",
            //       textBaseline: "middle",
            //     },
            //     name: "operator-symbol",
            //   });
            // }

            // edge end
            group.addShape("line", {
              attrs: {
                x1: -size[0] / 2,
                x2: -size[0] / 2 + 6,
                y1: 0,
                y2: 0,
                lineWidth: 1,
                stroke: "rgb(19, 33, 92)",
              },
            });
            group.addShape("circle", {
              attrs: {
                r: 2,
                x: -size[0] / 2 + 6,
                y: 0,
                fill: "rgb(19, 33, 92)",
              },
            });
            return keyShape;
          },
          update: undefined,
        },
        "rect"
      );

      // edge
      G6.registerEdge(
        "round-poly",
        {
          getControlPoints: (cfg) => {
            const { startPoint, endPoint } = cfg;
            return [
              startPoint,
              {
                x: startPoint.x,
                y: endPoint.y,
              },
              endPoint,
            ];
          },
          setState(name, value, item) {
            console.log("name, value, item", name, value, item);
            if (name === "running") {
              // const shape = group.get("children")[0];
              const shape = item.get("keyShape");
              let index = 0;
              // Define the animation
              shape.animate(
                () => {
                  index++;
                  if (index > 9) {
                    index = 0;
                  }
                  const res = {
                    lineDash: [4, 2, 1, 2],
                    lineDashOffset: index,
                  };
                  // returns the modified configurations here, lineDash and lineDashOffset here
                  return res;
                },
                {
                  repeat: true, // whether executes the animation repeatly
                  duration: 3000, // the duration for executing once
                }
              );
            }
          },
        },
        "polyline"
      );

      const data = {
        id: "root",
        // label: "demonstrated",
        label: this.fittingString(
          `Generated Texts`,
          this.filterData.maxWidth,
          this.filterData.fontSize
        ),
        children: [
          {
            id: "child-a",
            label: "Keyword1",
            children: [
              {
                id: "child-a-1",
                label: this.fittingString(
                  `Prompt of the 1st concept (optional)`,
                  this.filterData.maxWidth,
                  this.filterData.fontSize
                ),
              },
            ],
          },
          {
            id: "child-b",
            label: "Keyword2",
            children: [
              {
                id: "child-b-1",
                label: this.fittingString(
                  `Prompt of the 2nd concept (optional)`,
                  this.filterData.maxWidth,
                  this.filterData.fontSize
                ),
              },
            ],
          },
        ],
      };

      G6.Util.traverseTree(data, (subtree) => {
        if (subtree.level === undefined) subtree.level = 0;
        subtree.children?.forEach((child) => (child.level = subtree.level + 1));
        switch (subtree.level) {
          case 0:
            subtree.type = "root";
            break;
          case 1:
            subtree.type = "level1node";
            break;
          default:
            subtree.type = "othernode";
        }
      });
      const container = document.getElementById("mountNode");
      const width = container.scrollWidth;
      const height = (container.scrollHeight || 500) - 30;
      this.graph = new G6.TreeGraph({
        container: "mountNode",
        width,
        height,
        fitView: true,
        layout: {
          type: "dendrogram",
          direction: "RL",
          nodeSep: 100,
          rankSep: 200,
          // getHGap: function getHGap() {
          //   return 50;
          // },
          // getVGap: function getVGap() {
          //   return 200;
          // },
        },
        defaultEdge: {
          type: "round-poly",
          sourceAnchor: 0,
          targetAnchor: 1,
          style: {
            radius: 8,
            stroke: "rgb(19, 33, 92)",
          },
        },
        defaultNode: {
          anchorPoints: [
            [0.9, 0.5],
            [0, 0.5],
          ],
        },
        nodeStateStyles: {
          hover: {
            fill: "#fff",
            shadowBlur: 30,
            shadowColor: "#ddd",
          },
          operatorhover: {
            "operator-box": {
              opacity: 1,
            },
          },
        },
        modes: {
          // default: ["zoom-canvas", "drag-canvas"],
        },
      });
      this.graph.on("afterlayout", (e) => {
        // console.log('e', e, graph.getEdges())
        const edges = this.graph.getEdges();
        edges.forEach((edge) => this.graph.setItemState(edge, "running", true));
      });
      // this.graph.on("node:mouseenter", (e) => {
      //   if (e.target.get("name")?.includes("operator")) {
      //     this.graph.setItemState(e.item, "operatorhover", true);
      //   } else {
      //     this.graph.setItemState(e.item, "hover", true);
      //   }
      // });
      // this.graph.on("node:mouseleave", (e) => {
      //   this.graph.setItemState(e.item, "operatorhover", false);
      //   this.graph.setItemState(e.item, "hover", false);
      // });

      this.graph.on("node:click", (evt) => {
        // const { item } = evt;
        const name = evt.shape.cfg.name;
        this.currentNodeShape = evt.shape;
        if (name === "collapse-icon") {
          this.$emit("generatedText", true);
        }
        if (name === "agree-image-shape") {
          this.giveItemFeedback(1);

          // evt.shape.find((item) => {
          //   console.log('item', item)
          //   // return item.attr('fill') === 'red'; // 找到首个填充为红色的图形
          // })
          // console.log('evt.shape', evt.shape)
        }
        if (name === "disagree-image-shape") {
          this.giveItemFeedback(0);
        }
      });
      this.graph.data(data);
      if (typeof window !== "undefined")
        window.onresize = () => {
          if (!this.graph || this.graph.get("destroyed")) return;
          console.log(
            "container",
            container.clientWidth,
            container.scrollWidth,
            container.scrollHeight
          );
          if (!container || !container.clientWidth || !container.clientHeight)
            return;
          this.graph.changeSize(container.clientWidth, container.clientHeight);
          this.graph.fitView();
        };
      this.graph.render();
    },
    fittingString(str, maxWidth, fontSize, arr = [], num = 1) {
      let currentWidth = 0;
      let res = "";
      let newNum = num + 1;
      const pattern = new RegExp("[\u4E00-\u9FA5]+"); // distinguish the Chinese charactors and letters
      str.split("").forEach((letter, i) => {
        if (currentWidth > maxWidth) return;
        if (pattern.test(letter)) {
          // Chinese charactors
          currentWidth += fontSize;
        } else {
          // get the width of single letter according to the fontSize
          currentWidth += G6.Util.getLetterWidth(letter, fontSize);
        }
        if (currentWidth > maxWidth) {
          arr.push(str.substr(0, i));
          //   console.log('str.substr(0, i)', i, str.substr(0, i))
          //   console.log('str.substr(i)', str.substr(i))
          this.fittingString(str.substr(i), maxWidth, fontSize, arr, newNum);
          // res = `${str.substr(0, i)}\n${str.substr(i)}`;
        }
        // console.log('str.substr(i)',i, str.substr(i))
        if (num === arr.length) {
          arr.push(str.substr(i));
        }
        res = arr.length ? arr.join("\n") : str;
      });
      return res;
    },
    giveItemFeedback(flag) {
      console.log(
        "this.currentTargetKnowledge",
        this.currentTargetKnowledge,
        this.currentSourceKnowledge
      );
      if (!this.currentTargetKnowledge || !this.currentSourceKnowledge) {
        // remove  || this.currentSourceKnowledge === '.' || this.currentTargetKnowledge ==='.'
        this.$notify({
          title: "warning",
          message: "Please select prompts first.",
          type: "warning",
        });
        return;
      }
      if (!this.knowledge_text) {
        this.$notify({
          title: "warning",
          message: "There are no generated texts.",
          type: "warning",
        });
        return;
      }
      this.$emit("giveEvaluate", flag);
    },
  },
};
</script>
