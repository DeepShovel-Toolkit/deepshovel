<template>
  <div :id="'nodeItem' + id" :ref="'nodeItem' + id"></div>
</template>
<script>
import G6 from "@antv/g6";
export default {
  props: {
    nodeData: {
      type: Object,
      default: () => {},
    },
    isSelected: {
      type: Boolean,
      default: false,
    },
    lastNode: {
      type: Object,
      default: null,
    },
  },
  data() {
    return {
      graph: null,
      nodes: [],
      edges: [],
      id: "0",
      width: 0,
      height: 100,
      container: null,
      lastSelected: null,
      defaultNodeConfig: {},
    };
  },
  watch: {
    nodeData(nv) {
      if (nv && this.id !== nv.id) {
        this.init();
      }
    },
  },
  mounted() {
    if (this.nodeData) {
      this.init();
    }
    // graph.on('edge:click', (evt) => {
    //   console.log("click edge");
    // });
  },
  methods: {
    init() {
      if (this.graph) {
        // this.graph.findAll("node", (node) => {
        //   console.log('node', node)
        //   node.destroy()
        // });
        // this.graph.findAll("edge", (edge) => {
        //   console.log('edge', edge)
        //   edge.destroy()
        // });
        this.graph.destroy();
        this.defaultNodeConfig = {};
      }
      this.initData();
      this.$nextTick(() => {
        this.initGraph();
        this.registerGraph();
      });
    },
    initData() {
      this.nodes = this.nodeData.nodes;
      this.edges = this.nodeData.edges;
      this.id = this.isSelected ? `s${this.nodeData.id}` : this.nodeData.id;
      this.$nextTick(() => {
        this.container = document.getElementById(`nodeItem${this.id}`);
        this.width = this.container.scrollWidth || 500;
        this.edges.forEach((edge) => {
          edge.style.stroke = "#304156";
          //   console.log(edge.style.endArrow);
          //   if (edge.id !== "edge0") edge.style.endArrow.fill = "#F6BD16";
        });
      });
    },
    initGraph() {
      this.graph = new G6.Graph({
        container: `nodeItem${this.id}`,
        width: this.width,
        height: this.height,
        // translate the graph to align the canvas's center, support by v3.5.1
        // fitCenter: true,
        fitView: true,
        fitViewPadding: this.fitWidth(),
        defaultNode: {
          size: 15,
          style: {
            lineWidth: 2,
            fill: "#DEE9FF",
            stroke: "#5B8FF9",
          },
        },
        layout: {
          type: "force",
          nodeSize: 30,
          // nodeSpacing: this.isSelected ? 30 : 0,
          //   preventOverlap: true,
          // alpha: this.isSelected ? 0.4 : 0,
          linkDistance: 100,
          preventOverlap: true,
          // nodeStrength: this.isSelected ? 10 : 0,
          edgeStrength: 1,
        },
        // layout: {
        //   preventOverlap: true,
        //   preventOverlapPdding: 20, // 可选
        //   nodeSize: 60,
        //   nodeSpacing: 30
        // },
        modes: {
          // behaviors
          // default: ["drag-node"],
        },
        edgeStateStyles: {
          // 鼠标点击边，即 click 状态为 true 时的样式
          click: {
            stroke: "steelblue",
          },
        },
      });
    },
    registerGraph() {
      this.graph.data({
        nodes: this.nodes,
        edges: this.edges,
      });
      this.graph.render();
      this.graph.on("edge:click", (evt) => {
        if (this.lastNode) {
          this.graph.setItemState(this.lastNode, "selected", false);
        }
        this.handleEdgeClick(evt);
        this.$emit("lastSelectedNode", this.lastSelected);
      });
      //   if (typeof window !== "undefined")
      //     window.onresize = () => {
      //       if (!this.graph || this.graph.get("destroyed")) return;
      //       if (
      //         !this.container ||
      //         !this.container.scrollWidth ||
      //         !this.container.scrollHeight
      //       )
      //         return;
      //       this.graph.changeSize(
      //         this.container.scrollWidth,
      //         this.container.scrollHeight
      //       );
      //     };
    },
    handleEdgeClick(event) {
      const { item } = event;
      const id = item._cfg.id;
      const currentEdge = this.edges.find((i) => i.id === id);
      console.log("currentEdge", currentEdge);
      this.graph.setItemState(item, "selected", true);
      this.lastSelected = item;
      const paperId = currentEdge.paperId;
      window.open(`https://www.acemap.info/paper/${paperId}`, "_blank");
    },
    fitWidth() {
      let padding = 10;
      if (this.width >= 700 && this.width < 1000) {
        padding = 50;
      } else if (this.width >= 1000) {
        padding = 80;
      } else if (this.width >= 500 && this.width < 700) {
        padding = 20;
      }
      return padding;
    },
  },
};
</script>
